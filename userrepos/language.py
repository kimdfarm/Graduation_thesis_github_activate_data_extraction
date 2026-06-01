import base64
import os
import pandas as pd
import requests
import time
import api  # 💡 이전 코드에서 사용했던 api.py 모듈 연동

def get_github_languages(name):
    # 💡 안전장치: 내 컴퓨터 실제 저장 경로 구조를 유연하게 탐색
    primary_path = f"data/{name}/{name}_github_repositories_analysis.csv"
    secondary_path = f"data/{name}_github_repositories_analysis.csv"
    
    if os.path.exists(primary_path):
        target_path = primary_path
    elif os.path.exists(secondary_path):
        target_path = secondary_path
    else:
        print(f"⚠️  [오류] {name} 사용자의 레포지토리 분석 CSV 파일이 존재하지 않습니다.")
        print(f"📁 확인한 경로: \n1) {primary_path}\n2) {secondary_path}")
        return

    # CSV 파일 읽기 및 리스트 변환
    repos_df = pd.read_csv(target_path)
    repos = repos_df['name'].dropna().tolist()

    outputs = []

    # 💡 수정: 바깥 함수와 이름이 겹치지 않도록 내부 함수 이름 변경
    def fetch_repo_languages(owner, repo):
        url = f"https://api.github.com/repos/{owner}/{repo}/languages"

        github_headers = {
            'User-Agent': 'Zapier-GitHub-Analyzer', 
            'Accept': 'application/vnd.github.v3+json',
            'Authorization': f'Bearer {api.GIThubAPI}' # 💡 토큰 인증 활성화로 403/404 방지
        }

        try:
            response = api.safe_github_get(url)

            if response.status_code == 404:
                print(f"  -> {repo}: 저장소가 비어있거나 찾을 수 없음 (404)")
                return None
                
            if not response.ok:
                raise Exception(f"GitHub API 에러 발생: {response.status_code} {response.reason}")

            languages_data = response.json()
            total_bytes = sum(languages_data.values())

            # 단위 변환
            if total_bytes >= 1024 * 1024:
                project_size_string = f"{total_bytes / (1024 * 1024):.2f} MB"
            else:
                project_size_string = f"{total_bytes / 1024:.2f} KB"

            # 언어별 비중 계산
            language_percentages = {}
            for lang, bytes_val in languages_data.items():
                if total_bytes > 0:
                    percentage = (bytes_val / total_bytes) * 100
                    language_percentages[lang] = f"{percentage:.1f}%"
                else:
                    language_percentages[lang] = "0.0%"

            # 정제 결과 딕셔너리
            result = {
                'repo_name': repo,
                'full_name': f"{owner}/{repo}",
                'total_code_size': project_size_string,
                'total_bytes': total_bytes,
                'language_distribution': str(language_percentages), # 💡 CSV 저장 시 깨짐 방지를 위해 문자열로 변환
                'raw_languages_bytes': str(languages_data)
            }
            return result

        except Exception as e:
            print(f"❌ {repo} 분석 중 오류 발생: {e}")
            return None

    # 저장소 순회 시작
    print(f"🚀 {name} 사용자의 모든 저장소 언어 분석 시작...")
    for index, repo_name in enumerate(repos):
        repo_name = str(repo_name).strip()
        print(f" [{index + 1}/{len(repos)}] {repo_name} 분석 중...")
        
        output = fetch_repo_languages(name, repo_name)
        if output:
            outputs.append(output)
            
        

    # 최종 결과 CSV 저장
    if outputs:
        output_df = pd.DataFrame(outputs)
        save_dir = f"data/{name}"
        os.makedirs(save_dir, exist_ok=True)
        
        save_path = f"{save_dir}/{name}_github_languages.csv"
        output_df.to_csv(save_path, index=False, encoding="utf-8-sig")
        print(f"\n🎉 분석 완료! 결과 파일이 저장되었습니다 ➡️ {save_path}")
    else:
        print("\n⚠️ 저장할 수 있는 언어 분석 데이터가 없습니다.")

# 실행
# get_github_languages(name)