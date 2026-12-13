# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv
from decimal import Decimal, DecimalException

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            if 설정["이름"] == "운동기록":
                시간값 = 원값.strip()

                if 시간값.endswith("시간"):
                    분 = Decimal(시간값[:-2].strip()) * 60
                elif 시간값.endswith("분"):
                    분 = Decimal(시간값[:-1].strip())
                else:
                    분 = Decimal(시간값)

                # 유한한 정수 분만 사용한다.
                if not 분.is_finite() or 분 != 분.to_integral_value():
                    raise ValueError

                값 = int(분)
            else:
                값 = int(원값.replace(",", ""))

        except (ValueError, DecimalException, OverflowError):
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별 합계, 건수, 최댓값을 구한다."""
    합계 = {}
    건수 = {}
    최대 = {}

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 합계:
            합계[분류] = 0
            건수[분류] = 0
            최대[분류] = 값

        합계[분류] += 값
        건수[분류] += 1

        if 값 > 최대[분류]:
            최대[분류] = 값

    return 합계, 건수, 최대


def 집계_출력하기(제목, 집계, 단위):
    """분류별 집계 결과를 큰 값부터 출력한다."""
    print()
    print("[%s]" % 제목)

    for 분류 in sorted(집계, key=lambda k: -집계[k]):
        print("  %-12s %10s %s" % (분류, format(집계[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    합계, 건수, 최대 = 묶기(남김)

    집계_출력하기("분류별 합계", 합계, 단위)
    집계_출력하기("분류별 건수", 건수, "건")
    집계_출력하기("분류별 최댓값", 최대, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")

def 분류_찾기(남김, 찾을_분류):
    """입력한 분류와 일치하는 기록만 돌려준다."""
    찾은_행 = []

    for 날짜, 분류, 값 in 남김:
        if 분류 == 찾을_분류:
            찾은_행.append((날짜, 분류, 값))

    return 찾은_행

def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)

    찾을_종목 = input("\n찾을 종목을 입력하세요 (건너뛰려면 Enter): ").strip()

    if 찾을_종목:
        찾은_행 = 분류_찾기(남김, 찾을_종목)

        if 찾은_행:
            print("\n[%s 검색 결과]" % 찾을_종목)
            분석하고_출력하기(찾은_행, 설정)
        else:
            print("해당 종목의 유효한 기록이 없습니다.")


if __name__ == "__main__":
    main()
