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
def issue_comment_message(owner):
    # 1. CSV 읽기
    repo_df = pd.read_csv(f"data/{owner}/{owner}_github_repositories_analysis.csv")

    def issue_comment_message(owner, repo_name):
        comments_list = []

        page = 1
        for _ in range(100):  # 최대 100 페이지까지 시도
            # GitHub Repository Issues Comments API 주소
            url = f"https://api.github.com/repos/{owner}/{repo_name}/issues/comments?per_page=100&page={page}"
            headers = {
                'User-Agent': 'Zapier-Automation-Agent',
                'Accept': 'application/vnd.github.v3+json',
                'Authorization': f'Bearer {api.GIThubAPI}'
            }

            try:
                response = requests.get(url, headers=headers)
                
                if response.status_code == 404:
                    break
                if not response.ok:
                    raise Exception(f"HTTP error! status: {response.status_code}")
                    
                comments_json = response.json()
                
                # 더 이상 가져올 댓글 데이터가 없으면 페이지 루프 탈출
                if not comments_json or len(comments_json) == 0:
                    break
                
                # 가져온 JSON 데이터(딕셔너리 리스트) 가공
                for item in comments_json:
                    if not item or not isinstance(item, dict):
                        continue
                    
                    body_text = item.get('body', '')
                    
                    # (선택 사항) 무의미한 메시지 거르고 싶다면 활성화
                    # if is_no_message(body_text): continue

                    # 순수 딕셔너리 구조에서 데이터 추출 (item.get_comments() 사용 불가)
                    comments_list.append({
                        'repo_name': repo_name,                  # 어떤 레포지토리의 이슈 댓글인지 기록
                        'comment_id': item.get('id'),
                        # issue_url 예시: "https://api.github.com/repos/owner/repo/issues/123" -> 마지막 숫자 추출
                        'issue_number': item.get('issue_url', '').split('/')[-1], 
                        'author': item.get('user', {}).get('login') if item.get('user') else 'Unknown',
                        'body': body_text,
                        'created_at': item.get('created_at'),
                        'updated_at': item.get('updated_at'),
                        # reactions 구조에서 👍 개수 가져오기
                        'reactions_thumbs_up': item.get('reactions', {}).get('+1', 0)
                    })
                        
                print(f"{repo_name} - 페이지 {page} 완료 (현재 누적: {len(comments_list)}개)")
                page += 1  # 다음 페이지로 넘어가기
            except Exception as e:
                print(f"{repo_name} 분석 중 에러 발생: {e}")
                return {'error': str(e)}

        # -----------------------------------------------------------------
        # 모든 페이지 검색이 끝난 후 저장 (들여쓰기 위치 수정)
        # -----------------------------------------------------------------
        if len(comments_list) > 0:
            os.makedirs(f"data/{owner}", exist_ok=True)
            file_path = f"data/{owner}/{owner}_issues.csv"
            
            is_file_exist = os.path.exists(file_path)
            dfm = pd.DataFrame(comments_list)
            dfm.to_csv(
                file_path,
                mode='a',
                index=False,
                header=not is_file_exist,  # 최초 1회만 헤더 생성
                encoding="utf-8-sig"
            )
            print(f"💾 {repo_name} - {len(comments_list)}개의 데이터 저장 완료.")
        else:
            print(f"❌ {repo_name} - 저장할 데이터가 없습니다.")

    # ⭐ 2. 데이터프레임의 특정 컬럼('name')을 순회
    for repo in repo_df['name'].dropna():
        repo = str(repo).strip()
        print(f"\n🚀 {repo} 레포지토리 분석 시작...")
        issue_comment_message(owner, repo)

    print("\n🎉 모든 레포지토리 분석 및 실시간 대용량 파일 저장이 안전하게 완료되었습니다!")
# issue_comment_message(owner)

