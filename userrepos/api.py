import requests
import time

GIThubAPI = "YOUR_GITHUB_TOKEN_HERE"  # 깃허브 API 토큰을 여기에 입력하세요
from datetime import datetime

def safe_github_get(url):
    """
    깃허브 API를 호출할 때 횟수 제한(Rate Limit)과 네트워크 끊김을 
    자동으로 감시하고 유연하게 속도를 조절하는 안전 마스터 함수
    """
    headers = {
        'User-Agent': 'Zapier-GitHub-Analyzer', 
        'Accept': 'application/vnd.github.v3+json',
        'Authorization': f'Bearer {GIThubAPI}'
    }

    try:
        response = requests.get(url, headers=headers)

        # 1. 404 에러는 데이터가 없는 것이므로 호출 부서에 그대로 전달
        if response.status_code == 404:
            return response

        # 2. 403 제한 또는 권한 에러 방어
        if response.status_code == 403:
            remaining = response.headers.get('X-RateLimit-Remaining', '1')
            
            if remaining == '0':
                reset_time = int(response.headers.get('X-RateLimit-Reset', time.time() + 60))
                sleep_duration = max(reset_time - int(time.time()), 10)
                print(f"🚨 [API 한도 고갈] {sleep_duration}초 동안 대기 후 부활합니다...")
                time.sleep(sleep_duration)
                return safe_github_get(url) # 재귀 호출로 재시도
            else:
                print("⚠️ 권한 오류(403)가 발생했습니다. 토큰을 확인하세요.")
                return response

        # 3. 정상 응답(200)일 때 실시간 가변 속도 조절 (Dynamic Sleep)
        if response.ok:
            now = datetime.now()
            minute = now.minute
            remineMinute = 60 - minute
            remaining = int(response.headers.get('X-RateLimit-Remaining', 5000))
            
            if remaining > 1000:
                time.sleep(0.1)  # 💡 횟수 넉넉할 땐 초고속 질주 (0.1초만 쉼)
                print(f"✅ API 잔여 횟수: {remaining}. 빠르게 달려갑니다!")
            elif remaining> remineMinute*60:
                time.sleep(0.5)  # 💡 중간 정도 남았을 땐 적당히 여유 있게 (0.5초 쉼)
                print(f"⚠️ API 잔여 횟수: {remaining}. 조금 천천히 달립니다...")                
            else:
                remaining_seconds = remineMinute * 60
                sleep_time = min(remaining_seconds / max(1, remaining), 5.0)
                time.sleep(sleep_time)  # 💡 거의 바닥나면 거북이 모드 (2초 쉼)
                print(f"⚠️ API 잔여 횟수: {remaining}. 최대한 조심히 다루겠습니다...")

        return response

    except requests.exceptions.ConnectionError:
        # 📡 원격 호스트 강제 끊김(10054) 방어
        print("📡 네트워크 끊김 감지(10054). 서버가 진정될 때까지 5초 쉰 후 다시 시도합니다...")
        time.sleep(5)
        return safe_github_get(url) # 재시도
        
    except Exception as e:
        print(f"❌ safe_github_get 실행 중 돌발 에러: {e}")
        return None