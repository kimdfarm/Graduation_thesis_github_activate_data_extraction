import requests
import pandas as pd
import time
import api
import os

# owner = "gvanrossum"
def contributors_message(owner):
    # 1. CSV 읽기
    repo_df = pd.read_csv(f"data/{owner}/{owner}_github_repositories_analysis.csv")

    def contributors(owner, repo_name):
        # 누적할 리스트 변수들
        logins = []
        contributions_list = []  # 💡 이름을 확실하게 구분하여 int 덮어쓰기 방지!
        types = []

        page = 1
        for _ in range(100):  # 최대 100 페이지까지 시도
            url = f"https://api.github.com/repos/{owner}/{repo_name}/contributors?per_page=100&page={page}"
            headers = {
                'User-Agent': 'Zapier-Automation-Agent',
                'Accept': 'application/vnd.github.v3+json',
                'Authorization': f'Bearer {api.GIThubAPI}'
            }

            try:
                response = api.safe_github_get(url)
                
                # 404 에러 (레포지토리가 비어있거나 없는 경우) 처리
                if response.status_code == 404:
                    break
                if not response.ok:
                    raise Exception(f"HTTP error! status: {response.status_code}")
                    
                commits_json = response.json()
                
                # 가져온 데이터가 없으면 페이지 루프 탈출
                if not commits_json:
                    break
                
                # 데이터 가공 및 분석
                for item in commits_json:
                    if not item or not isinstance(item, dict):
                        continue
                    
                    # 안전하게 데이터 추출
                    login = item.get('login')
                    cnt = item.get('contributions') # 💡 개별 숫자는 임시 변수 'cnt'로 받기
                    account_type = item.get('type')
                    
                    # 리스트에 차곡차곡 추가 (이제 절대 에러 안 남)
                    logins.append(login)
                    contributions_list.append(cnt)
                    types.append(account_type)

                print(f"   -> {repo_name} - 페이지 {page} 완료")
                page += 1  # 다음 페이지로 넘어가기

            except Exception as e:
                print(f"❌ {repo_name} 분석 중 에러 발생: {e}")
                return {'error': str(e)}

        # -----------------------------------------------------------------
        # 모든 페이지 루프가 '완전히 끝난 후' 누적된 리스트로 데이터프레임 빌드
        # -----------------------------------------------------------------
        if logins:
            dfm = pd.DataFrame({
                'repo_name': repo_name,  
                'idname': logins,
                'contributions': contributions_list, # 💡 수정된 리스트 적용
                'type': types
            })
            
            # data 폴더 생성 및 저장 위치 지정
            os.makedirs(f"data/{owner}", exist_ok=True)
            file_path = f"data/{owner}/{owner}_contributors.csv"
            
            is_file_exist = os.path.exists(file_path)
            
            dfm.to_csv(
                file_path,
                mode='a',
                index=False,
                header=not is_file_exist,  # 헤더 중복 삽입 철저히 방지
                encoding="utf-8-sig"
            )
            print(f"💾 {repo_name} 데이터 저장 성공! (누적 완료)")
        else:
            print(f"⚠️ {repo_name} - 저장할 데이터가 없습니다.")

    # ⭐ 2. 데이터프레임의 특정 컬럼('name')을 순회
    for repo in repo_df['name'].dropna():
        repo = str(repo).strip()
        print(f"\n🚀 {repo} 레포지토리 분석 시작...")
        contributors(owner, repo)

    print("\n🎉 모든 레포지토리 분석 및 실시간 대용량 파일 저장이 안전하게 완료되었습니다!")
# contributors_message(owner)

