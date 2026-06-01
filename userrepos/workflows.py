import requests
import pandas as pd
import time
import api
import os

 # owner = "gvanrossum"
# 1. 레포지토리 목록 CSV 읽기
def actions_workflows_message(owner):
    repo_df = pd.read_csv(f"data/{owner}/{owner}_github_repositories_analysis.csv")

    def actions_workflows_message(owner, repo_name):
        workflows_list = []
        page = 1

        for _ in range(100):  # 워크플로우 개수는 보통 많지 않으므로 10페이지 설정
            # ⭐ GitHub Repository Actions Workflows API 주소
            url = f"https://api.github.com/repos/{owner}/{repo_name}/actions/workflows?per_page=100&page={page}"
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
                    
                res_json = response.json()
                
                # ⭐ 중요: 워크플로우 API는 데이터가 'workflows' 키 내부에 리스트로 들어있습니다.
                workflows_data = res_json.get('workflows', [])
                
                # 가져온 워크플로우 데이터가 없으면 페이지 루프 탈출
                if not workflows_data or len(workflows_data) == 0:
                    break
                
                # 데이터 가공
                for item in workflows_data:
                    if not item or not isinstance(item, dict):
                        continue

                    workflows_list = []
                    workflows_list.append({
                        'workflow_id': item.get('id'),
                        'repo_name': repo_name,                  # 어떤 레포지토리의 워크플로우인지 기록
                        'name': item.get('name'),                # 워크플로우 이름 (예: CI, Deploy)
                        'path': item.get('path'),                # yml 파일 경로 (예: .github/workflows/ci.yml)
                        'state': item.get('state'),              # 활성화 상태 (active, disabled_manually 등)
                        'created_at': item.get('created_at'),
                        'updated_at': item.get('updated_at'),
                        'html_url': item.get('html_url')         # 깃허브 웹에서 볼 수 있는 주소
                    })
                        
                print(f"{repo_name} - Actions 워크플로우 페이지 {page} 완료 (현재 누적: {len(workflows_list)}개)")
                page += 1  # 다음 페이지로 넘어가기
            except Exception as e:
                print(f"{repo_name} Actions 워크플로우 분석 중 에러 발생: {e}")
                return {'error': str(e)}

        # -----------------------------------------------------------------
        # 모든 페이지 검색이 끝난 후 CSV에 추가(Append) 저장
        # -----------------------------------------------------------------
        if len(workflows_list) > 0:
            os.makedirs(f"data/{owner}", exist_ok=True)
            file_path = f"data/{owner}/{owner}_actions_workflows.csv"
            
            is_file_exist = os.path.exists(file_path)
            dfm = pd.DataFrame(workflows_list)
            dfm.to_csv(
                file_path,
                mode='a',
                index=False,
                header=not is_file_exist,  # 파일이 처음 생길 때만 컬럼명(헤더) 작성
                encoding="utf-8-sig"
            )
            print(f"💾 {repo_name} - {len(workflows_list)}개의 워크플로우 데이터 저장 완료.")
        else:
            print(f"❌ {repo_name} - 저장할 워크플로우 데이터가 없습니다.")

    # ⭐ 2. 데이터프레임의 'name' 컬럼을 순회하며 실행
    for repo in repo_df['name'].dropna():
        repo = str(repo).strip()
        print(f"\n🚀 {repo} 레포지토리 Actions 워크플로우 수집 시작...")
        actions_workflows_message(owner, repo)

    print("\n🎉 모든 레포지토리의 Actions 워크플로우 분석 및 저장이 완료되었습니다!")
# actions_workflows_message(owner)

