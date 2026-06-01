import base64
import os
import pandas as pd
import requests
import api
# name = "kimdfarm"
def get_github_readme(name):
    repos = pd.read_csv(f"data/{name}/{name}_github_repositories_analysis.csv")
    repos = repos['name'].tolist()
    def get_github_readme(owner, repo):
        url = f"https://api.github.com/repos/{owner}/{repo}/contents/README.md"

        github_headers = {
            'User-Agent': 'Zapier-GitHub-Analyzer', 
            'Accept': 'application/vnd.github.v3+json'
            # 만약 토큰이 필요하다면 아래 주석을 해제하고 사용하세요.
            # , 'Authorization': 'Bearer YOUR_GITHUB_TOKEN'
        }

        try:
            # 1. GitHub API 호출
            response = api.safe_github_get(url)

            if not response.ok:
                raise Exception(f"GitHub API 에러 발생: {response.status_code} {response.reason}")

            # JSON 데이터 파싱
            repo_data = response.json()

            # 2 & 3. 🔓 포장 풀기 (Base64 -> 일반 UTF-8 텍스트 변환)
            # 파이썬의 base64.b64decode는 내부적으로 줄바꿈(\n)을 자동으로 무시하므로, 
            # 자바스크립트처럼 문자열을 정제(.replace(/\n/g, ''))할 필요가 없습니다.
            encoded_content = repo_data.get('content', '')
            decoded_bytes = base64.b64decode(encoded_content)
            decoded_text = decoded_bytes.decode('utf-8')

            # 4. AI 분석 노드로 넘겨줄 최종 정제된 딕셔너리 반환
            result = {
                'repo_name': repo,
                'full_name': f"{owner}/{repo}",
                'file_name': repo_data.get('name'),
                'html_url': repo_data.get('html_url'),
                'readme_raw_text': decoded_text
            }

            return result

        except Exception as e:
            print(f"워크플로우 실행 중 오류 발생: {e}")
            return {'error': str(e)}
    OUTLIST = []
    for repo in repos:
        repo = repo.strip()  
        output = get_github_readme(name, repo)
        OUTLIST.append(output)
    output_df = pd.DataFrame(OUTLIST)
    os.makedirs(f"data/{name}", exist_ok=True)
    output_df.to_csv(f"data/{name}/{name}_github_readmes.csv", index=False, encoding="utf-8-sig")
    print("README 분석 결과가 github_readmes.csv 파일로 저장되었습니다.")

# get_github_readme(name)