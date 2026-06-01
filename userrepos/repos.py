import requests
import pandas as pd
import os
import time
import api
## username =  'gvanrossum'
def get_github_repositories(username):
    output_dir = f"data/{username}"  # 저장할 폴더 경로


    # 2. 폴더가 존재하지 않으면 자동으로 생성 (exist_ok=True는 이미 폴더가 있어도 에러를 내지 마라는 뜻)
    os.makedirs(output_dir, exist_ok=True)

    # Zapier 입력 데이터 처리 (값이 없으면 기본값 사용)

    os.makedirs(f"data/{username}", exist_ok=True)
    github_headers = {
        'Accept': 'application/vnd.github.v3+json',
        'User-Agent': 'Zapier-Fetch-Request'
    }

    all_repos = []
    page = 1

    try:
        for _ in range(100):
            url = f"https://api.github.com/users/{username}/repos?per_page=100&page={page}&sort=updated"
            
            # HTTP GET 요청 전송
            response = api.safe_github_get(url)
            
        
            # 응답 코드가 200번대가 아니면 예외 발생
            if not response.ok:
                raise Exception(f"GitHub API Error: {response.status_code} {response.reason}")
            
            repos_data = response.json()
            
            # 데이터가 없으면 반복문 탈출
            if not repos_data:
                break
                
            # 데이터 가공 (필수 정보만 추출)
            parsed_repos = []
            for repo in repos_data:
                parsed_repos.append({
                    'name': repo.get('name'),
                    'full_name': repo.get('full_name'),
                    'description': repo.get('description'),
                    'main_language': repo.get('language'),
                    'is_fork': repo.get('fork'),
                    'stars': repo.get('stargazers_count'),
                    'updated_at': repo.get('updated_at')
                })
                
            all_repos.extend(parsed_repos)
            
            # 100개보다 적게 가져왔다면 다음 페이지가 없으므로 탈출
            if len(repos_data) < 100:
                break
                
            page += 1

    # -------------------------------------------------------------
        # Pandas DataFrame으로 변환 후 CSV 저장 로직
        # -------------------------------------------------------------
        df = pd.DataFrame(all_repos)
        repos = df['name']  # DataFrame을 리스트로 변환
        repos = pd.Series(repos)  # 다시 DataFrame으로 변환
        # 엑셀에서 한글 깨짐을 방지하기 위해 utf-8-sig 인코딩을 사용합니다.
        file_name = f"data/{username}/{username}_github_repositories_analysis.csv"
        f2 = rf"data/{username}/{username}_github_repositories.csv"
        df.to_csv(file_name, index=False, encoding="utf-8-sig")

        repos.to_csv(f2, index=False, encoding="utf-8-sig")
        print(f"성공적으로 {file_name} 파일이 저장되었습니다.")
    except Exception as e:
        print(f"에러 발생: {e}")
