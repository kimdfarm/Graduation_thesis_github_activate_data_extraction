import gzip
import json
import os
import urllib.request
from datetime import datetime, time, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import sys

# 1. 저장할 폴더 이름 설정
folder_name = "user"

# [치트키] 폴더가 없으면 컴퓨터가 알아서 자동으로 생성함 (있으면 통과)
os.makedirs(folder_name, exist_ok=True)
# 1. 설정
FIRST_DATE = datetime(2012, 2, 12)
START_DATE = datetime(2023, 1,1)
END_DATE = datetime(2026, 5, 25)

# 조사 대상 명단 (Set으로 만들면 검색 속도가 최적화됩니다)
TARGET_USERS = {"torvalds", "gvanrossum", "mojombo", "ai7dnn", "kimdfarm"}

MAX_WORKERS = 8  # 내 네트워크 속도에 맞게 조절 (8~12 추천)
headers = {'User-Agent': 'Mozilla/5.0'}

# 파일 쓰기 충돌 방지용 자물쇠와 진행도 카운터 변수
file_lock = threading.Lock()
counter_lock = threading.Lock()
processed_count = 0
total_tasks = 0

def process_single_hour_multi(date_str, hour):
    """스레드 하나가 파일 1개를 다운로드해서 명단의 모든 사람과 대조하는 함수"""
    global processed_count
    url = f"https://data.gharchive.org/{date_str}-{hour}.json.gz"
    
    # 사람별로 이번 시간대에 찾은 데이터를 임시로 담을 바구니
    found_data = {user: [] for user in TARGET_USERS}
    has_data = False

    try:
        print(f"📦 다운로드 및 분석 중: {date_str} {hour:02d}:00")
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as response:
            with gzip.GzipFile(fileobj=response) as gz:
                for line in gz:
                    event = json.loads(line.decode('utf-8'))
                    login_user = event.get('actor', {}).get('login')
                    
                    # 핵심: 현재 줄의 유저가 우리 명단(Set)에 있는지 단 한 방에 대조!
                    if login_user in TARGET_USERS:
                        found_data[login_user].append(event)
                        has_data = True
                        print(f"✅ {login_user}의 이벤트 발견! (총 {len(found_data[login_user])}개) - {event.get('type')} at {event.get('created_at')}")

        # 찾은 데이터가 하나라도 있다면 파일에 기록
        if has_data:
            with file_lock:
                for user, events in found_data.items():
                    if events:
                        output_filename = f"user/{user}_pure_python_history.json"
                        with open(output_filename, "a", encoding="utf-8") as f:
                            for ev in events:
                                f.write(json.dumps(ev, ensure_ascii=False) + ",\n")

    except Exception as e:
        # 404 에러나 타임아웃은 빈 파일이거나 네트워킹 문제이므로 넘김
        pass
    finally:
        # 작업이 성공하든 실패하든 카운터를 올려서 진행도를 갱신합니다.
        with counter_lock:
            processed_count += 1
            percent = (processed_count / total_tasks) * 100
            # \r을 쓰면 줄바꿈을 하지 않고 맨 앞으로 돌아가서 글자를 덮어씁니다 (실시간 게이지 효과)
            sys.stdout.write(f"\r⏳ 진행 상황: [{processed_count}/{total_tasks}] 파일 완료 ({percent:.2f}%)")
            sys.stdout.flush()
            time.sleep(0.5)  # 너무 빠르게 진행 상황이 갱신되면 콘솔이 너무 빨리 깜빡이므로 약간의 딜레이를 줍니다.


def pure_python_pipeline(start_date, end_date):
    global total_tasks
    if start_date < FIRST_DATE:
        start_date = FIRST_DATE

    # 2. 작업 큐(URL 리스트) 만들기
    tasks = []
    current_date = start_date
    while current_date <= end_date:
        date_str = current_date.strftime("%Y-%m-%d")
        for hour in range(24):
            tasks.append((date_str, hour))
        current_date += timedelta(days=1)
    
    total_tasks = len(tasks)
    print(f"[순수 파이썬 엔지니어링] 총 {total_tasks}개 파일 스캔 시작...")
    print(f"타겟 명단: {list(TARGET_USERS)}")
    print("--------------------------------------------------")

    # 기존에 혹시 남아있을 파일 초기화 및 JSON 배열 열기('[')
    for user in TARGET_USERS:
        with open(f"user/{user}_pure_python_history.json", "w", encoding="utf-8") as f:
            f.write("[\n")

    # 3. 멀티스레드 구동
    try:
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = [executor.submit(process_single_hour_multi, d, h) for d, h in tasks]
            for future in as_completed(futures):
                pass
    except KeyboardInterrupt:
        print("\n사용자에 의해 중단되었습니다. 프로세스를 강제 종료합니다.")
        os._exit(1)

    # 4. 마무리 작업: 파일 맨 뒤의 콤마를 제거하고 대괄호(']') 닫기
    print("\n스캔 완료! 파일 최종 문법 교정 중...")
    for user in TARGET_USERS:
        filename = f"user/{user}_pure_python_history.json"
        if os.path.exists(filename):
            with open(filename, "r+", encoding="utf-8") as f:
                content = f.read().strip()
                if content.endswith(","):
                    f.seek(len(content) - 1)
                    f.truncate()
                f.write("\n]")
    print("모든 개발자의 개인 파일 생성이 완료되었습니다!")

# 실행
start_time = datetime.now()

pure_python_pipeline(START_DATE, END_DATE)
end_time = datetime.now()
print(f"⏱️ 총 소요 시간: {end_time - start_time}")