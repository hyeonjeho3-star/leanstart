"""
Configuration Manager
RAG 시스템 설정 관리 도구

Author: RAG Document Search System
Date: 2025-11-06
"""

import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, Any


class ConfigManager:
    """설정 파일 관리 클래스"""

    def __init__(self, config_path: str = "config.json"):
        """
        ConfigManager 초기화

        Args:
            config_path (str): 설정 파일 경로
        """
        self.config_path = Path(config_path)
        self.config = {}

        # 설정 로드
        self.load()

    def load(self) -> Dict:
        """
        설정 파일 로드

        Returns:
            Dict: 설정 딕셔너리
        """
        if not self.config_path.exists():
            print(f"⚠️ 설정 파일이 없습니다: {self.config_path}")
            print("기본 설정을 생성합니다...")
            self.create_default_config()

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)

            print(f"✅ 설정 로드 완료: {self.config_path}")
            return self.config

        except Exception as e:
            print(f"❌ 설정 로드 실패: {e}")
            return {}

    def save(self) -> bool:
        """
        현재 설정을 파일에 저장

        Returns:
            bool: 성공 여부
        """
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)

            print(f"✅ 설정 저장 완료: {self.config_path}")
            return True

        except Exception as e:
            print(f"❌ 설정 저장 실패: {e}")
            return False

    def get(self, section: str, key: str = None, default=None) -> Any:
        """
        설정 값 가져오기

        Args:
            section (str): 섹션 이름 (예: 'embedding', 'search')
            key (str): 키 이름 (None이면 전체 섹션 반환)
            default: 기본값

        Returns:
            Any: 설정 값

        Examples:
            >>> config.get('embedding', 'use_gpu')
            True
            >>> config.get('search')
            {'type': 'hybrid', 'vector_weight': 0.7, ...}
        """
        if section not in self.config:
            return default

        if key is None:
            return self.config.get(section, default)

        return self.config.get(section, {}).get(key, default)

    def set(self, section: str, key: str, value: Any) -> bool:
        """
        설정 값 변경

        Args:
            section (str): 섹션 이름
            key (str): 키 이름
            value (Any): 설정 값

        Returns:
            bool: 성공 여부

        Examples:
            >>> config.set('search', 'top_k', 5)
            True
        """
        if section not in self.config:
            self.config[section] = {}

        self.config[section][key] = value

        print(f"✅ 설정 변경: {section}.{key} = {value}")
        return True

    def backup(self, backup_dir: str = "backups") -> str:
        """
        현재 설정을 백업

        Args:
            backup_dir (str): 백업 디렉토리

        Returns:
            str: 백업 파일 경로
        """
        try:
            # 백업 디렉토리 생성
            backup_path = Path(backup_dir)
            backup_path.mkdir(exist_ok=True)

            # 백업 파일명 (타임스탬프 포함)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = backup_path / f"config_backup_{timestamp}.json"

            # 백업
            shutil.copy2(self.config_path, backup_file)

            print(f"✅ 설정 백업 완료: {backup_file}")
            return str(backup_file)

        except Exception as e:
            print(f"❌ 백업 실패: {e}")
            return ""

    def restore(self, backup_file: str) -> bool:
        """
        백업에서 설정 복원

        Args:
            backup_file (str): 백업 파일 경로

        Returns:
            bool: 성공 여부
        """
        try:
            backup_path = Path(backup_file)

            if not backup_path.exists():
                print(f"❌ 백업 파일이 없습니다: {backup_file}")
                return False

            # 현재 설정 백업 (안전을 위해)
            self.backup()

            # 복원
            shutil.copy2(backup_path, self.config_path)

            # 재로드
            self.load()

            print(f"✅ 설정 복원 완료: {backup_file}")
            return True

        except Exception as e:
            print(f"❌ 복원 실패: {e}")
            return False

    def create_default_config(self):
        """기본 설정 파일 생성"""
        default_config = {
            "embedding": {
                "model": "ko-sroberta",
                "model_path": "models/onnx/ko-sroberta.onnx",
                "use_gpu": True,
                "gpu_provider": "CUDAExecutionProvider",
                "dimension": 768
            },
            "search": {
                "type": "hybrid",
                "vector_weight": 0.7,
                "bm25_weight": 0.3,
                "top_k": 3,
                "min_score": 0.3
            },
            "llm": {
                "model": "qwen2.5:7b",
                "temperature": 0.7,
                "max_tokens": 512,
                "ollama_host": "http://127.0.0.1:11434"
            },
            "cache": {
                "enabled": True,
                "max_size": 100,
                "ttl_seconds": 3600
            },
            "vector_db": {
                "collection_name": "rag_documents",
                "persist_directory": "data/vector_db",
                "distance_metric": "l2"
            },
            "chunking": {
                "chunk_size": 500,
                "chunk_overlap": 100
            },
            "ui": {
                "port": 7860,
                "share": False,
                "theme": "soft",
                "server_name": "0.0.0.0"
            },
            "monitor": {
                "enabled": True,
                "port": 7861,
                "log_max_size": 100
            }
        }

        self.config = default_config
        self.save()

    def print_config(self):
        """설정 내용을 보기 좋게 출력"""
        print("\n" + "=" * 70)
        print(" RAG 시스템 설정")
        print("=" * 70)

        for section, values in self.config.items():
            print(f"\n[{section}]")
            for key, value in values.items():
                print(f"  {key}: {value}")

        print("\n" + "=" * 70)

    def validate(self) -> bool:
        """
        설정 유효성 검사

        Returns:
            bool: 유효하면 True
        """
        required_sections = [
            'embedding', 'search', 'llm', 'cache', 'vector_db', 'chunking', 'ui'
        ]

        for section in required_sections:
            if section not in self.config:
                print(f"❌ 필수 섹션 누락: {section}")
                return False

        # 범위 검사
        if not (0.0 <= self.get('search', 'vector_weight', 0) <= 1.0):
            print(f"❌ vector_weight는 0.0~1.0 사이여야 합니다")
            return False

        if not (0.0 <= self.get('llm', 'temperature', 0) <= 2.0):
            print(f"❌ temperature는 0.0~2.0 사이여야 합니다")
            return False

        print("✅ 설정 유효성 검사 통과")
        return True


def main():
    """CLI 인터페이스"""
    import argparse

    parser = argparse.ArgumentParser(
        description="RAG 시스템 설정 관리 도구"
    )

    parser.add_argument(
        "--show",
        action="store_true",
        help="현재 설정 표시"
    )

    parser.add_argument(
        "--get",
        nargs=2,
        metavar=("SECTION", "KEY"),
        help="설정 값 조회 (예: --get search top_k)"
    )

    parser.add_argument(
        "--set",
        nargs=3,
        metavar=("SECTION", "KEY", "VALUE"),
        help="설정 값 변경 (예: --set search top_k 5)"
    )

    parser.add_argument(
        "--backup",
        action="store_true",
        help="현재 설정 백업"
    )

    parser.add_argument(
        "--restore",
        type=str,
        metavar="BACKUP_FILE",
        help="백업에서 설정 복원"
    )

    parser.add_argument(
        "--validate",
        action="store_true",
        help="설정 유효성 검사"
    )

    parser.add_argument(
        "--config",
        type=str,
        default="config.json",
        help="설정 파일 경로 (기본: config.json)"
    )

    args = parser.parse_args()

    # ConfigManager 생성
    config = ConfigManager(args.config)

    # 명령 실행
    if args.show:
        config.print_config()

    elif args.get:
        section, key = args.get
        value = config.get(section, key)
        print(f"{section}.{key} = {value}")

    elif args.set:
        section, key, value = args.set

        # 타입 추론
        try:
            # 숫자 변환 시도
            if '.' in value:
                value = float(value)
            else:
                value = int(value)
        except ValueError:
            # 불리언 변환 시도
            if value.lower() in ['true', 'false']:
                value = value.lower() == 'true'
            # 그 외는 문자열 그대로

        config.set(section, key, value)
        config.save()

    elif args.backup:
        config.backup()

    elif args.restore:
        config.restore(args.restore)

    elif args.validate:
        config.validate()

    else:
        # 기본: 설정 표시
        config.print_config()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
