import requests
import pandas as pd
import time
import api
import os

def is_no_message(message):
    msg_lower = message.lower()
    return (
        message == "" or 
        len(message) < 6 or 
        message == "." or 
        len(msg_lower.split()) <= 5
    )

# owner = "gvanrossum"
# 1. CSV 읽기
def commit_message(owner):
    repo_df = pd.read_csv(f"data/{owner}/{owner}_github_repositories_analysis.csv")

    def commit_message(owner, repo_name):
        # 누적할 변수들은 page 루프 바깥에 선언합니다.
        messagesss = []
        full_date = []
        fnnames = []
        logins = []
        page = 1

        for _ in range(100):  # 페이지 루프는 무한 루프로 시작해서 내부에서 break로 탈출하는 방식이 가장 깔끔합니다.
            url = f"https://api.github.com/repos/{owner}/{repo_name}/commits?per_page=100&page={page}"
            headers = {
                'User-Agent': 'Zapier-Automation-Agent',
                'Accept': 'application/vnd.github.v3+json',
                'Authorization': f'Bearer {api.GIThubAPI}'
            }

            try:
                response = api.safe_github_get(url)
                
                if response.status_code == 404:
                    break
                if not response.ok:
                    raise Exception(f"HTTP error! status: {response.status_code}")
                    
                commits_json = response.json()
                
                # 가져온 커밋 데이터가 없으면 페이지 루프 탈출
                if not commits_json:
                    break
                
                # 커밋 내역 데이터 가공 및 분석
                for item in commits_json:
                    if not item or not isinstance(item, dict):
                        continue
                    
                    # 1. 커밋 본문 오브젝트 안전하게 추출
                    commit_obj = item.get('commit')
                    if not isinstance(commit_obj, dict):
                        commit_obj = {}
                        
                    message = commit_obj.get('message', '').strip() if commit_obj else ""
                    
                    # 2. 깃허브 연동 계정(author) 및 실제 Git 내장 프로필(commit_author) 안전 추출
                    author_obj = item.get('author')
                    if not isinstance(author_obj, dict):
                        author_obj = {}
                        
                    commit_author_obj = commit_obj.get('author') if commit_obj else {}
                    if not isinstance(commit_author_obj, dict):
                        commit_author_obj = {}
                    
                    # 3. 로그인 ID (깃허브 닉네임)
                    login = author_obj.get('login', '로그인 없음') if author_obj else '로그인 없음'
                    
                    # 4. 실명 또는 기입된 이름 (orname)
                    idname = commit_author_obj.get('name', '이름 없음') if commit_author_obj else '이름 없음'
                    
                    # 5. 날짜 경로 교정 및 추출 (T를 잘라 날짜만 깔끔하게 보관)
                    raw_date = commit_author_obj.get('date', '날짜 없음') if commit_author_obj else '날짜 없음'
                    date = raw_date.split('T')[0] if 'T' in str(raw_date) else raw_date
                    
                    # 데이터 배열에 차곡차곡 보관
                    messagesss.append(message)
                    full_date.append(date)
                    fnnames.append(idname)
                    logins.append(login)

                print(f"{repo_name} - 페이지 {page} 완료")
                page += 1  # 다음 페이지로 넘어가기

            except Exception as e:
                print(f"{repo_name} 분석 중 에러 발생: {e}")
                return {'error': str(e)}

        # -----------------------------------------------------------------
        # 중요: 모든 페이지 루프가 '완전히 끝난 후' 누적된 리스트로 데이터프레임 빌드
        # -----------------------------------------------------------------
        if messagesss:
            dfm = pd.DataFrame({
                'repo_name': repo_name,  # 단일 문자열을 주면 리스트 길이에 맞춰 자동 복사됩니다.
                'login': logins,
                'name': fnnames,
                'message': messagesss,
                "date": full_date
            })
            
            # data 폴더 생성 및 저장 위치 지정
            os.makedirs(f"data/{owner}", exist_ok=True)
            file_path = f"data/{owner}/{owner}_commits.csv"
            
            # 파일이 이미 존재하면 헤더를 False, 파일이 처음 생성되는 거라면 True
            is_file_exist = os.path.exists(file_path)
            
            dfm.to_csv(
                file_path,
                mode='a',
                index=False,
                header=not is_file_exist,  # 중간에 헤더 글자가 반복해서 끼어드는 것을 철저히 방지
                encoding="utf-8-sig"
            )
        else:
            print(f"{repo_name} - 저장할 데이터가 없습니다.")

    # ⭐ 2. 데이터프레임의 특정 컬럼('name')을 순회
    for repo in repo_df['name'].dropna():
        repo = str(repo).strip()
        print(f"🚀 {repo} 레포지토리 분석 시작...")
        commit_message(owner, repo)

    print("\n🎉 모든 레포지토리 분석 및 실시간 대용량 파일 저장이 안전하게 완료되었습니다!")
# commit_message(owner)