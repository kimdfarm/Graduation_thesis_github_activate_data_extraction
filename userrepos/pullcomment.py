import requests
import pandas as pd
import time
import api
import os

def is_no_message(message):
    if not message:
        return True
    msg_lower = message.lower()
    return (
        message == "" or 
        len(message) < 6 or 
        message == "." or 
        len(msg_lower.split()) <= 5
    )

# owner = "gvanrossum"
def pr_comment_message(owner):
    # 1. 레포지토리 목록 CSV 읽기
    repo_df = pd.read_csv(f"data/{owner}/{owner}_github_repositories_analysis.csv")

    def pr_comment_message(owner, repo_name):
        pr_comments_list = []
        page = 1
        for _ in range(100):  # 최대 100 페이지까지 시도
            # ⭐ GitHub Repository Pull Requests Comments API 주소
            url = f"https://api.github.com/repos/{owner}/{repo_name}/pulls/comments?per_page=100&page={page}"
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
                    
                comments_json = response.json()
                
                # 더 이상 가져올 데이터가 없으면 페이지 루프 탈출
                if not comments_json or len(comments_json) == 0:
                    break
                
                # 가져온 JSON 데이터 가공
                for item in comments_json:
                    if not item or not isinstance(item, dict):
                        continue
                    
                    body_text = item.get('body', '')
                    
                    # (선택 사항) 무의미한 메시지 필터링
                    # if is_no_message(body_text): continue

                    # PR 댓글 전용 스펙에 맞춰 데이터 추출
                    pr_comments_list.append({
                        'repo_name': repo_name,                  # 어떤 레포지토리의 PR 댓글인지 기록
                        'comment_id': item.get('id'),
                        'pull_request_review_id': item.get('pull_request_review_id'),
                        # pull_request_url 예시: "https://api.github.com/repos/owner/repo/pulls/12" -> 마지막 숫자 추출
                        'pr_number': item.get('pull_request_url', '').split('/')[-1], 
                        'author': item.get('user', {}).get('login') if item.get('user') else 'Unknown',
                        'path': item.get('path'),              # 리뷰가 달린 파일 경로 (예: src/main.py)
                        'line': item.get('line'),              # 리뷰가 달린 코드 라인 번호
                        'body': body_text,                     # 리뷰 내용
                        'created_at': item.get('created_at'),
                        'updated_at': item.get('updated_at'),
                        # 반응(이모지 👍) 개수 수집
                        'reactions_thumbs_up': item.get('reactions', {}).get('+1', 0)
                    })
                        
                print(f"{repo_name} - PR 댓글 페이지 {page} 완료 (현재 누적: {len(pr_comments_list)}개)")
                page += 1  # 다음 페이지로 넘어가기
            except Exception as e:
                print(f"{repo_name} PR 댓글 분석 중 에러 발생: {e}")
                return {'error': str(e)}

        # -----------------------------------------------------------------
        # 모든 페이지 검색이 끝난 후 CSV에 추가(Append) 저장
        # -----------------------------------------------------------------
        if len(pr_comments_list) > 0:
            os.makedirs(f"data/{owner}", exist_ok=True)
            file_path = f"data/{owner}/{owner}_pr_comments.csv"
            
            is_file_exist = os.path.exists(file_path)
            dfm = pd.DataFrame(pr_comments_list)
            dfm.to_csv(
                file_path,
                mode='a',
                index=False,
                header=not is_file_exist,  # 파일이 처음 생길 때만 컬럼명(헤더) 작성
                encoding="utf-8-sig"
            )
            print(f"💾 {repo_name} - {len(pr_comments_list)}개의 PR 댓글 데이터 저장 완료.")
        else:
            print(f"❌ {repo_name} - 저장할 PR 댓글 데이터가 없습니다.")

    # ⭐ 2. 데이터프레임의 'name' 컬럼을 순회하며 실행
    for repo in repo_df['name'].dropna():
        repo = str(repo).strip()
        print(f"\n🚀 {repo} 레포지토리 PR 댓글 수집 시작...")
        pr_comment_message(owner, repo)

    print("\n🎉 모든 레포지토리의 PR 댓글 분석 및 저장이 완료되었습니다!")

# pr_comment_message(owner)