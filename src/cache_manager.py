"""
Cache Manager Module
쿼리 결과 캐싱 시스템 (LRU + TTL)

Author: RAG Document Search System
Date: 2025-11-06
"""

import hashlib
import time
import logging
from typing import Any, Optional, Dict
from collections import OrderedDict
from threading import Lock

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CacheManager:
    """
    LRU 캐시 + TTL 기반 쿼리 결과 캐싱 시스템

    Features:
    - LRU (Least Recently Used) 정책
    - TTL (Time To Live) 지원
    - 스레드 안전 (Thread-safe)
    - 캐시 통계 제공
    """

    def __init__(
        self,
        max_size: int = 100,
        ttl: int = 3600,
        enable_stats: bool = True
    ):
        """
        CacheManager 초기화

        Args:
            max_size (int): 최대 캐시 크기 (기본: 100개)
            ttl (int): Time To Live 초 단위 (기본: 3600초 = 1시간)
            enable_stats (bool): 통계 수집 활성화 (기본: True)
        """
        self.max_size = max_size
        self.ttl = ttl
        self.enable_stats = enable_stats

        # 캐시 저장소 (OrderedDict로 LRU 구현)
        self.cache: OrderedDict[str, Dict] = OrderedDict()

        # 스레드 안전성을 위한 락
        self.lock = Lock()

        # 통계
        self.stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0,
            'expired': 0,
            'total_requests': 0
        }

        logger.info(f"CacheManager 초기화 완료")
        logger.info(f"  최대 크기: {max_size}개")
        logger.info(f"  TTL: {ttl}초 ({ttl/3600:.1f}시간)")

    def get_cache_key(self, query: str) -> str:
        """
        쿼리 문자열로부터 캐시 키를 생성합니다 (MD5 해시).

        Args:
            query (str): 쿼리 문자열

        Returns:
            str: MD5 해시 키
        """
        # 공백 정규화 (앞뒤 공백 제거, 중간 공백 하나로 통일)
        normalized_query = " ".join(query.split())

        # 소문자로 변환 (대소문자 무시)
        normalized_query = normalized_query.lower()

        # MD5 해시
        hash_key = hashlib.md5(normalized_query.encode('utf-8')).hexdigest()

        return hash_key

    def get(self, query: str) -> Optional[Any]:
        """
        캐시에서 쿼리 결과를 조회합니다.

        Args:
            query (str): 검색 쿼리

        Returns:
            Optional[Any]: 캐시된 결과 (없으면 None)
        """
        with self.lock:
            self.stats['total_requests'] += 1

            key = self.get_cache_key(query)

            # 캐시에 없음
            if key not in self.cache:
                self.stats['misses'] += 1
                logger.debug(f"Cache MISS: {query[:50]}")
                return None

            # 캐시 항목 가져오기
            cache_entry = self.cache[key]
            result = cache_entry['result']
            timestamp = cache_entry['timestamp']

            # TTL 체크
            elapsed = time.time() - timestamp
            if elapsed > self.ttl:
                # 만료됨
                del self.cache[key]
                self.stats['expired'] += 1
                self.stats['misses'] += 1
                logger.debug(f"Cache EXPIRED: {query[:50]} (age: {elapsed:.1f}s)")
                return None

            # 캐시 히트 - LRU 업데이트 (맨 뒤로 이동)
            self.cache.move_to_end(key)
            self.stats['hits'] += 1
            logger.debug(f"Cache HIT: {query[:50]} (age: {elapsed:.1f}s)")

            return result

    def set(self, query: str, result: Any):
        """
        쿼리 결과를 캐시에 저장합니다.

        Args:
            query (str): 검색 쿼리
            result (Any): 쿼리 결과
        """
        with self.lock:
            key = self.get_cache_key(query)

            # 이미 있으면 업데이트
            if key in self.cache:
                self.cache.move_to_end(key)
                self.cache[key] = {
                    'result': result,
                    'timestamp': time.time(),
                    'query': query
                }
                logger.debug(f"Cache UPDATE: {query[:50]}")
                return

            # 캐시 크기 체크 - LRU 제거
            if len(self.cache) >= self.max_size:
                # 가장 오래된 항목 제거 (맨 앞)
                oldest_key, oldest_entry = self.cache.popitem(last=False)
                self.stats['evictions'] += 1
                logger.debug(f"Cache EVICT: {oldest_entry['query'][:50]}")

            # 새 항목 추가
            self.cache[key] = {
                'result': result,
                'timestamp': time.time(),
                'query': query
            }

            logger.debug(f"Cache SET: {query[:50]} (size: {len(self.cache)}/{self.max_size})")

    def clear(self):
        """캐시를 완전히 비웁니다."""
        with self.lock:
            cleared_count = len(self.cache)
            self.cache.clear()
            logger.info(f"캐시 전체 삭제: {cleared_count}개 항목")

    def remove(self, query: str) -> bool:
        """
        특정 쿼리의 캐시를 삭제합니다.

        Args:
            query (str): 검색 쿼리

        Returns:
            bool: 삭제 성공 여부
        """
        with self.lock:
            key = self.get_cache_key(query)

            if key in self.cache:
                del self.cache[key]
                logger.debug(f"Cache REMOVE: {query[:50]}")
                return True

            return False

    def get_stats(self) -> Dict:
        """
        캐시 통계를 반환합니다.

        Returns:
            Dict: 통계 정보
        """
        with self.lock:
            total_requests = self.stats['total_requests']
            hits = self.stats['hits']
            misses = self.stats['misses']

            hit_rate = hits / total_requests if total_requests > 0 else 0.0

            return {
                'total_requests': total_requests,
                'hits': hits,
                'misses': misses,
                'hit_rate': hit_rate,
                'evictions': self.stats['evictions'],
                'expired': self.stats['expired'],
                'current_size': len(self.cache),
                'max_size': self.max_size,
                'ttl_seconds': self.ttl
            }

    def reset_stats(self):
        """통계를 초기화합니다."""
        with self.lock:
            self.stats = {
                'hits': 0,
                'misses': 0,
                'evictions': 0,
                'expired': 0,
                'total_requests': 0
            }
            logger.info("캐시 통계 초기화 완료")

    def get_cache_info(self) -> Dict:
        """
        캐시의 상세 정보를 반환합니다.

        Returns:
            Dict: 캐시 항목 정보
        """
        with self.lock:
            current_time = time.time()

            items = []
            for key, entry in self.cache.items():
                age = current_time - entry['timestamp']
                items.append({
                    'key': key,
                    'query': entry['query'],
                    'age_seconds': round(age, 1),
                    'ttl_remaining': round(self.ttl - age, 1)
                })

            return {
                'total_items': len(items),
                'items': items
            }


if __name__ == "__main__":
    print("=" * 70)
    print(" CacheManager 테스트")
    print("=" * 70)

    # 캐시 매니저 생성 (테스트용 작은 크기)
    cache = CacheManager(max_size=5, ttl=10, enable_stats=True)

    # 테스트 1: 기본 저장/조회
    print("\n[테스트 1] 기본 저장/조회")
    print("-" * 70)

    cache.set("2024년 매출액은?", {"answer": "50억원", "score": 0.95})
    result = cache.get("2024년 매출액은?")
    print(f"조회 결과: {result}")

    # 대소문자 및 공백 무시 테스트
    result2 = cache.get("  2024년  매출액은?  ")
    print(f"공백 정규화 조회: {result2}")

    # 테스트 2: LRU 제거
    print("\n[테스트 2] LRU 제거 (max_size=5)")
    print("-" * 70)

    for i in range(1, 8):
        query = f"질문 {i}"
        cache.set(query, f"답변 {i}")
        print(f"저장: {query} (캐시 크기: {cache.get_stats()['current_size']}/5)")

    stats = cache.get_stats()
    print(f"\n제거된 항목 수: {stats['evictions']}개")

    # 테스트 3: TTL 만료
    print("\n[테스트 3] TTL 만료 (10초)")
    print("-" * 70)

    cache.clear()
    cache.set("테스트 질문", "테스트 답변")
    print("저장 직후 조회:", cache.get("테스트 질문"))

    print("5초 대기...")
    time.sleep(5)
    print("5초 후 조회:", cache.get("테스트 질문"))

    print("6초 더 대기...")
    time.sleep(6)
    result = cache.get("테스트 질문")
    print(f"11초 후 조회: {result} (만료됨)")

    # 테스트 4: 통계
    print("\n[테스트 4] 캐시 통계")
    print("-" * 70)

    cache.clear()
    cache.reset_stats()

    # 여러 쿼리 실행
    for i in range(10):
        query = f"질문 {i % 3}"  # 0, 1, 2 반복
        cache.set(query, f"답변 {i}")

    for i in range(10):
        query = f"질문 {i % 3}"
        cache.get(query)

    stats = cache.get_stats()
    print(f"전체 요청: {stats['total_requests']}")
    print(f"히트: {stats['hits']}")
    print(f"미스: {stats['misses']}")
    print(f"히트율: {stats['hit_rate']:.1%}")
    print(f"제거됨: {stats['evictions']}")
    print(f"만료됨: {stats['expired']}")
    print(f"현재 크기: {stats['current_size']}/{stats['max_size']}")

    print("\n" + "=" * 70)
    print(" 테스트 완료!")
    print("=" * 70)
