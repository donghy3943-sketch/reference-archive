# 레퍼런스 아카이브

출판 디자인 레퍼런스(출판사 브랜딩 · 디자인 가치 도서 · 그래픽 디자인)를 이미지 카드로 모아 보는 사이트.

- `data.json`: 사례 목록. 행마다 `[분류, 추가일, 사례명, 링크, 출판사·디자이너, 국가·연도, 디자인 포인트, 적용 아이디어, 태그]`. 이 파일이 원본(구글 시트는 12/16에 없앰).
- `img/`: 각 사례 원문 페이지의 대표 이미지(og:image), `img/map.json`이 링크와 파일을 잇는다.
- `tools/fetch_og.py`: `python3 -I tools/fetch_og.py data.json img` 로 아직 이미지가 없는 사례의 이미지를 받는다.

## 주간 베스트셀러

- 페이지 아래 `Bestseller` 섹션. 교보문고·예스24·알라딘·영풍문고의 소설·에세이·역사·인문 주간 베스트셀러와 표지 디자인 메모(서체·색상·그래픽), 주간 요약을 보여 준다.
- `bestsellers.json`: 주차(조사일)별 목록. 원본은 구글 문서 「주간 베스트셀러 조사」, 탭 하나가 조사일 하나.
- `img/bs/`: 표지 이미지.
- `tools/bestseller_from_gdoc.py`: 구글 문서 documents.get JSON을 받아 `python3 -I tools/bestseller_from_gdoc.py 문서.json bestsellers.json img/bs` 로 새 주차를 합치고 표지를 받는다.
