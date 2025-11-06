"""
Embedder Module
텍스트를 벡터 임베딩으로 변환하는 모듈

Author: RAG Document Search System
Date: 2025-11-05
"""

from typing import List, Union
import logging
import numpy as np
import torch

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    raise ImportError(
        "sentence-transformers가 설치되지 않았습니다. "
        "'pip install sentence-transformers'를 실행하세요."
    )

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Embedder:
    """텍스트를 벡터 임베딩으로 변환하는 클래스"""

    # 사용 가능한 한국어 모델
    MODELS = {
        'ko-sroberta': 'jhgan/ko-sroberta-multitask',
        'multilingual-e5': 'intfloat/multilingual-e5-base',
        'paraphrase-multilingual': 'sentence-transformers/paraphrase-multilingual-mpnet-base-v2',
        'all-MiniLM': 'sentence-transformers/all-MiniLM-L6-v2'  # 영어 전용 (비교용)
    }

    def __init__(
        self,
        model_name: str = 'ko-sroberta',
        device: str = None,
        batch_size: int = 32
    ):
        """
        Embedder 초기화

        Args:
            model_name (str): 사용할 모델 ('ko-sroberta', 'multilingual-e5' 등)
            device (str): 'cuda', 'cpu', 또는 None (자동 선택)
            batch_size (int): 배치 처리 크기

        Raises:
            ValueError: 지원하지 않는 모델명인 경우
        """
        if model_name not in self.MODELS:
            raise ValueError(
                f"지원하지 않는 모델: {model_name}. "
                f"사용 가능: {list(self.MODELS.keys())}"
            )

        self.model_name = model_name
        self.model_path = self.MODELS[model_name]
        self.batch_size = batch_size

        # 디바이스 설정
        if device is None:
            # RTX 5070 호환성 문제로 일단 CPU 사용
            # TODO: PyTorch 업데이트 시 CUDA 재활성화
            self.device = 'cpu'  # 'cuda' if torch.cuda.is_available() else 'cpu'
            if torch.cuda.is_available():
                logger.warning(
                    "GPU가 감지되었지만 호환성 문제로 CPU 모드로 실행합니다. "
                    "(RTX 5070 sm_120 미지원)"
                )
        else:
            self.device = device

        logger.info(f"Embedder 초기화 중...")
        logger.info(f"  모델: {self.model_path}")
        logger.info(f"  디바이스: {self.device}")

        # 모델 로드
        try:
            self.model = SentenceTransformer(self.model_path, device=self.device)
            self.embedding_dim = self.model.get_sentence_embedding_dimension()
            logger.info(f"  임베딩 차원: {self.embedding_dim}")
            logger.info(f"모델 로드 완료!")

        except Exception as e:
            logger.error(f"모델 로드 실패: {e}")
            raise

        # GPU 메모리 확인
        if self.device == 'cuda':
            self._log_gpu_memory()

    def encode(
        self,
        texts: Union[str, List[str]],
        show_progress: bool = False,
        normalize: bool = True
    ) -> np.ndarray:
        """
        텍스트를 임베딩 벡터로 변환합니다.

        Args:
            texts (str or List[str]): 변환할 텍스트 (단일 또는 리스트)
            show_progress (bool): 진행률 표시 여부
            normalize (bool): 벡터 정규화 여부

        Returns:
            np.ndarray: 임베딩 벡터 (shape: [num_texts, embedding_dim])

        Examples:
            >>> embedder = Embedder()
            >>> embedding = embedder.encode("안녕하세요")
            >>> embedding.shape
            (768,)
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
            # 임베딩 생성
            embeddings = self.model.encode(
                valid_texts,
                batch_size=self.batch_size,
                show_progress_bar=show_progress,
                convert_to_numpy=True,
                normalize_embeddings=normalize
            )

            logger.info(f"임베딩 생성 완료: shape={embeddings.shape}")

            # 단일 텍스트인 경우 1차원으로 반환
            if single_text:
                return embeddings[0]

            return embeddings

        except Exception as e:
            logger.error(f"임베딩 생성 실패: {e}")
            raise

    def encode_batch(
        self,
        texts: List[str],
        batch_size: int = None
    ) -> np.ndarray:
        """
        대량의 텍스트를 배치로 처리합니다.

        Args:
            texts (List[str]): 텍스트 리스트
            batch_size (int): 배치 크기 (None이면 기본값 사용)

        Returns:
            np.ndarray: 임베딩 벡터 배열
        """
        if batch_size is None:
            batch_size = self.batch_size

        return self.encode(texts, show_progress=True)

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

        Examples:
            >>> embedder = Embedder()
            >>> sim = embedder.similarity("안녕하세요", "안녕")
            >>> print(f"유사도: {sim:.3f}")
            유사도: 0.856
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

        Examples:
            >>> embedder = Embedder()
            >>> candidates = ["매출", "비용", "이익"]
            >>> results = embedder.find_most_similar("수익", candidates, top_k=2)
            >>> for idx, text, score in results:
            ...     print(f"{text}: {score:.3f}")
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

    def _log_gpu_memory(self):
        """GPU 메모리 사용량을 로그에 출력합니다."""
        try:
            if torch.cuda.is_available():
                allocated = torch.cuda.memory_allocated(0) / 1e6  # MB
                reserved = torch.cuda.memory_reserved(0) / 1e6
                logger.info(f"  GPU 메모리: {allocated:.1f}MB 할당, {reserved:.1f}MB 예약")
        except Exception as e:
            logger.debug(f"GPU 메모리 확인 실패: {e}")

    def get_model_info(self) -> dict:
        """모델 정보를 반환합니다."""
        return {
            'model_name': self.model_name,
            'model_path': self.model_path,
            'embedding_dim': self.embedding_dim,
            'device': self.device,
            'batch_size': self.batch_size
        }


def create_embeddings(
    texts: Union[str, List[str]],
    model_name: str = 'ko-sroberta'
) -> np.ndarray:
    """
    편의 함수: 텍스트를 임베딩으로 변환합니다.

    Args:
        texts (str or List[str]): 변환할 텍스트
        model_name (str): 사용할 모델명

    Returns:
        np.ndarray: 임베딩 벡터

    Examples:
        >>> embeddings = create_embeddings(["안녕", "반가워"])
        >>> embeddings.shape
        (2, 768)
    """
    embedder = Embedder(model_name=model_name)
    return embedder.encode(texts)


if __name__ == "__main__":
    # 간단한 테스트
    print("="*60)
    print("Embedder Test")
    print("="*60)

    # Embedder 초기화
    embedder = Embedder(model_name='ko-sroberta')

    # 모델 정보 출력
    info = embedder.get_model_info()
    print(f"\nModel Info:")
    for key, value in info.items():
        print(f"  {key}: {value}")

    # 단일 텍스트 임베딩
    text = "2024년 우리 회사의 총 매출액은 50억원입니다."
    embedding = embedder.encode(text)
    print(f"\nSingle text embedding:")
    print(f"  Text: {text}")
    print(f"  Embedding shape: {embedding.shape}")
    print(f"  First 5 values: {embedding[:5]}")

    # 다중 텍스트 임베딩
    texts = [
        "매출이 증가했습니다.",
        "영업이익이 성장했습니다.",
        "오늘 날씨가 좋습니다."  # 관련 없는 문장
    ]
    embeddings = embedder.encode(texts)
    print(f"\nMultiple texts embedding:")
    print(f"  Embeddings shape: {embeddings.shape}")

    # 유사도 테스트
    query = "수익이 늘었습니다."
    print(f"\nSimilarity test:")
    print(f"  Query: {query}")

    for text in texts:
        sim = embedder.similarity(query, text)
        print(f"  '{text}' -> {sim:.3f}")

    # Top-K 검색 테스트
    print(f"\nTop-K search:")
    results = embedder.find_most_similar(query, texts, top_k=2)
    for idx, text, score in results:
        print(f"  {idx+1}. '{text}' (score: {score:.3f})")

    print("\n" + "="*60)
