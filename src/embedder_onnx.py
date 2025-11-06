"""
ONNX Runtime Embedder Module
GPU 가속을 위한 ONNX 기반 임베더

Author: RAG Document Search System
Date: 2025-11-06
"""

from typing import List, Union
import logging
import numpy as np
from pathlib import Path
import onnxruntime as ort
from transformers import AutoTokenizer

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ONNXEmbedder:
    """ONNX Runtime을 사용한 GPU 가속 임베더"""

    def __init__(
        self,
        onnx_model_path: str = "models/onnx/ko-sroberta.onnx",
        tokenizer_path: str = "models/onnx",
        use_gpu: bool = True,
        batch_size: int = 32
    ):
        """
        ONNX Embedder 초기화

        Args:
            onnx_model_path (str): ONNX 모델 파일 경로
            tokenizer_path (str): 토크나이저 경로
            use_gpu (bool): GPU 사용 여부
            batch_size (int): 배치 처리 크기
        """
        self.onnx_model_path = Path(onnx_model_path)
        self.tokenizer_path = Path(tokenizer_path)
        self.batch_size = batch_size
        self.use_gpu = use_gpu
        self.embedding_dim = 768  # ko-sroberta dimension

        if not self.onnx_model_path.exists():
            raise FileNotFoundError(
                f"ONNX 모델이 없습니다: {self.onnx_model_path}\n"
                f"먼저 convert_to_onnx.py를 실행하세요."
            )

        logger.info(f"ONNX Embedder 초기화 중...")
        logger.info(f"  모델: {self.onnx_model_path}")
        logger.info(f"  GPU: {use_gpu}")

        # 프로바이더 설정
        if use_gpu:
            self.providers = [
                ('CUDAExecutionProvider', {
                    'device_id': 0,
                    'gpu_mem_limit': 12 * 1024 * 1024 * 1024,  # 12GB
                }),
                'CPUExecutionProvider'
            ]
        else:
            self.providers = ['CPUExecutionProvider']

        # ONNX Runtime 세션 생성
        try:
            logger.info(f"  사용 가능한 프로바이더: {ort.get_available_providers()}")

            self.session = ort.InferenceSession(
                str(self.onnx_model_path),
                providers=self.providers
            )

            active_provider = self.session.get_providers()[0]
            logger.info(f"  활성 프로바이더: {active_provider}")

            if use_gpu and active_provider != 'CUDAExecutionProvider':
                logger.warning(
                    f"GPU를 요청했지만 {active_provider}를 사용 중입니다."
                )

        except Exception as e:
            logger.error(f"ONNX Runtime 세션 생성 실패: {e}")
            raise

        # 토크나이저 로드
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(str(self.tokenizer_path))
            logger.info(f"  토크나이저 로드 완료")
        except Exception as e:
            logger.error(f"토크나이저 로드 실패: {e}")
            raise

        logger.info(f"ONNX Embedder 초기화 완료!")

    def encode(
        self,
        texts: Union[str, List[str]],
        show_progress: bool = False,
        normalize: bool = True
    ) -> np.ndarray:
        """
        텍스트를 임베딩 벡터로 변환합니다.

        Args:
            texts (str or List[str]): 변환할 텍스트
            show_progress (bool): 진행률 표시 (ONNX에서는 무시됨)
            normalize (bool): 벡터 정규화 여부

        Returns:
            np.ndarray: 임베딩 벡터
        """
        # 단일 텍스트를 리스트로 변환
        if isinstance(texts, str):
            texts = [texts]
            single_text = True
        else:
            single_text = False

        # 빈 텍스트 필터링
        valid_texts = [t for t in texts if t and t.strip()]
        if not valid_texts:
            logger.warning("빈 텍스트가 입력되었습니다.")
            return np.array([])

        logger.info(f"{len(valid_texts)}개 텍스트 임베딩 생성 중...")

        try:
            # 배치 처리
            all_embeddings = []

            for i in range(0, len(valid_texts), self.batch_size):
                batch_texts = valid_texts[i:i + self.batch_size]

                # 토크나이징
                inputs = self.tokenizer(
                    batch_texts,
                    return_tensors="np",
                    padding=True,
                    truncation=True,
                    max_length=512
                )

                # ONNX 추론
                onnx_inputs = {
                    'input_ids': inputs['input_ids'],
                    'attention_mask': inputs['attention_mask']
                }

                outputs = self.session.run(None, onnx_inputs)
                last_hidden_state = outputs[0]

                # Mean pooling
                attention_mask = inputs['attention_mask']
                mask_expanded = np.expand_dims(attention_mask, -1)
                sum_embeddings = np.sum(last_hidden_state * mask_expanded, axis=1)
                sum_mask = np.clip(np.sum(mask_expanded, axis=1), a_min=1e-9, a_max=None)
                batch_embeddings = sum_embeddings / sum_mask

                all_embeddings.append(batch_embeddings)

            # 모든 배치 결합
            embeddings = np.vstack(all_embeddings)

            # 정규화
            if normalize:
                norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
                embeddings = embeddings / np.clip(norms, a_min=1e-9, a_max=None)

            logger.info(f"임베딩 생성 완료: shape={embeddings.shape}")

            # 단일 텍스트인 경우 1차원으로 반환
            if single_text:
                return embeddings[0]

            return embeddings

        except Exception as e:
            logger.error(f"임베딩 생성 실패: {e}")
            raise

    def similarity(
        self,
        text1: Union[str, np.ndarray],
        text2: Union[str, np.ndarray]
    ) -> float:
        """
        두 텍스트의 코사인 유사도를 계산합니다.

        Args:
            text1 (str or np.ndarray): 첫 번째 텍스트 또는 임베딩
            text2 (str or np.ndarray): 두 번째 텍스트 또는 임베딩

        Returns:
            float: 코사인 유사도 (-1.0 ~ 1.0)
        """
        # 텍스트를 임베딩으로 변환
        if isinstance(text1, str):
            emb1 = self.encode(text1)
        else:
            emb1 = text1

        if isinstance(text2, str):
            emb2 = self.encode(text2)
        else:
            emb2 = text2

        # 코사인 유사도 계산
        similarity = np.dot(emb1, emb2) / (
            np.linalg.norm(emb1) * np.linalg.norm(emb2)
        )

        return float(similarity)

    def find_most_similar(
        self,
        query: str,
        candidates: List[str],
        top_k: int = 3
    ) -> List[tuple]:
        """
        쿼리와 가장 유사한 후보를 찾습니다.

        Args:
            query (str): 검색 쿼리
            candidates (List[str]): 후보 텍스트 리스트
            top_k (int): 상위 몇 개를 반환할지

        Returns:
            List[tuple]: (인덱스, 텍스트, 유사도) 튜플 리스트
        """
        # 쿼리 임베딩
        query_emb = self.encode(query)

        # 후보들 임베딩
        candidate_embs = self.encode(candidates)

        # 유사도 계산
        similarities = []
        for i, cand_emb in enumerate(candidate_embs):
            sim = np.dot(query_emb, cand_emb)
            similarities.append((i, candidates[i], float(sim)))

        # 유사도 순으로 정렬
        similarities.sort(key=lambda x: x[2], reverse=True)

        return similarities[:top_k]

    def get_model_info(self) -> dict:
        """모델 정보를 반환합니다."""
        return {
            'model_path': str(self.onnx_model_path),
            'embedding_dim': self.embedding_dim,
            'use_gpu': self.use_gpu,
            'active_provider': self.session.get_providers()[0],
            'batch_size': self.batch_size
        }


if __name__ == "__main__":
    # 간단한 테스트
    print("=" * 60)
    print("ONNX Embedder Test")
    print("=" * 60)

    # ONNX Embedder 초기화 (GPU)
    embedder_gpu = ONNXEmbedder(use_gpu=True)

    # 모델 정보 출력
    info = embedder_gpu.get_model_info()
    print(f"\nModel Info:")
    for key, value in info.items():
        print(f"  {key}: {value}")

    # 단일 텍스트 임베딩
    text = "2024년 우리 회사의 총 매출액은 50억원입니다."
    embedding = embedder_gpu.encode(text)
    print(f"\nSingle text embedding:")
    print(f"  Text: {text}")
    print(f"  Embedding shape: {embedding.shape}")
    print(f"  First 5 values: {embedding[:5]}")

    # 다중 텍스트 임베딩
    texts = [
        "매출이 증가했습니다.",
        "영업이익이 성장했습니다.",
        "오늘 날씨가 좋습니다."
    ]
    embeddings = embedder_gpu.encode(texts)
    print(f"\nMultiple texts embedding:")
    print(f"  Embeddings shape: {embeddings.shape}")

    # 유사도 테스트
    query = "수익이 늘었습니다."
    print(f"\nSimilarity test:")
    print(f"  Query: {query}")

    for text in texts:
        sim = embedder_gpu.similarity(query, text)
        print(f"  '{text}' -> {sim:.3f}")

    # Top-K 검색 테스트
    print(f"\nTop-K search:")
    results = embedder_gpu.find_most_similar(query, texts, top_k=2)
    for idx, text, score in results:
        print(f"  {idx+1}. '{text}' (score: {score:.3f})")

    print("\n" + "=" * 60)
