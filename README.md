# runcat-sports-runners

[RunCat Neo](https://runcat-dev.github.io/RunCatNeo/)용 운동 시리즈 커스텀 러너 모음입니다.
모든 러너는 높이 36px, 검정 단색, 투명 배경 PNG입니다.

| 러너 | 미리보기 | 크기 | 프레임 |
|---|---|---|---|
| Tennis Forehand | ![tennis-forehand](runners/tennis-forehand/preview.png) | 64×36 | 18 |
| Tennis Rally | ![tennis-rally](runners/tennis-rally/preview.png) | 100×36 | 18 |
| Soccer Shootout | ![soccer-shootout](runners/soccer-shootout/preview.png) | 100×36 | 16 |

## 사용 방법

1. `runners/<이름>/<이름>-frames.zip`을 내려받아 압축을 풉니다.
2. RunCat Neo 설정에서 **Add Custom Runner**를 누릅니다.
3. `<이름>-frame-0.png`부터 번호 순서대로 프레임을 추가하고 저장합니다.

## 폴더 구조

[Runner Gallery](https://github.com/runcat-dev/RunnerGallery)의 형식을 따릅니다.

```
runners/<이름>/
├── <이름>-frames.zip   # 프레임 PNG 묶음
├── metadata.json       # 작성자, 표시 이름, 태그
└── preview.png         # 움직이는 미리보기 (APNG)
```

## 다시 만들기

프레임은 `tools/make_runners.py`로 그립니다. 저장소 루트에서 실행하면 `runners/` 아래 파일을 다시 만듭니다.

```sh
pip install pillow
python3 tools/make_runners.py
```
