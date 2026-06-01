import ijson
import pandas as pd
import matplotlib.pyplot as plt
username = "torvalds"
path = rf"C:\_proj\user\{username}_pure_python_history.json" # 파일명 확인!

print("⏳ ijson을 이용해 대용량 JSON 배열을 안전하게 로딩 중입니다...")

# 1. JSON 배열 안의 객체들을 하나씩 스트리밍으로 읽어와 리스트에 담기
records = []
count = 0

with open(path, 'r', encoding='utf-8', errors='ignore') as f:
    parser = ijson.items(f, 'item')
    
    try:
        for item in parser:
            records.append(item)
            count += 1
            if count % 100000 == 0:
                print(f"-> {count}개 행 로드 완료...")
                
    except ijson.common.IncompleteJSONError as e:
        # 파일 맨 끝의 쉼표 오류나 잘린 부분을 만나면 이쪽으로 넘어옵니다.
        print("\n⚠️ 파일 끝부분에서 JSON 형식 오류를 발견했지만, 안전하게 무시하고 다음 단계로 진행합니다!")
        print(f"(정상적으로 확보된 데이터 개수: {count}개)")



if len(records) == 0:
    print("❌ 확보된 데이터가 없습니다. 파일 내용을 다시 확인해주세요.")
else:
    # 2. 완벽하게 파싱된 리스트를 데이터프레임으로 변환 (pd.read_json과 완벽히 동일한 결과)
    pdf = pd.DataFrame(records)
    print("\n✅ 데이터프레임 복원 성공!")
    print(pdf.head())

    # 3. type 컬럼 빈도수 계산
    dftype = pdf['type'].value_counts()
    print(rf"{username} [Event Type 빈도수]")
    print(dftype)

    # 4. 원 그래프(Pie Chart) 시각화
    plt.rcParams['font.family'] = 'Malgun Gothic' # 한글 깨짐 방지
    plt.rcParams['axes.unicode_minus'] = False

    plt.figure(figsize=(9, 9))
    plt.pie(
        dftype, 
        labels=dftype.index, 
        autopct='%1.1f%%', 
        startangle=140,
        colors=['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#b3de69', '#fdb462']
    )
    plt.title(f'{username} 데이터 분석: Event Type 분포', fontsize=16, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.show()
    import os

    pdf.to_csv(rf"C:\_proj\csv\{username}.csv", index=False, encoding='utf-8-sig')