# runcat-runners

[RunCat Neo](https://runcat-dev.github.io/RunCatNeo/)용 커스텀 러너 모음입니다.
모든 러너는 높이 36px, 검정 단색, 투명 배경 PNG이고, 주제별 폴더로 나뉩니다.

## sports

| 러너 | 미리보기 | 크기 | 프레임 |
|---|---|---|---|
| Tennis Forehand | ![tennis-forehand](sports/tennis-forehand/preview.png) | 64×36 | 18 |
| Tennis Rally | ![tennis-rally](sports/tennis-rally/preview.png) | 100×36 | 18 |
| Soccer Shootout | ![soccer-shootout](sports/soccer-shootout/preview.png) | 100×36 | 16 |
| Infinite Stairs | ![infinite-stairs](sports/infinite-stairs/preview.png) | 60×36 | 18 |
| Jump Rope | ![jump-rope](sports/jump-rope/preview.png) | 40×36 | 12 |

## music

| 러너 | 미리보기 | 크기 | 프레임 |
|---|---|---|---|
| Drummer | ![drummer](music/drummer/preview.png) | 60×36 | 16 |

## 사용 방법

1. `<주제>/<이름>/<이름>-frames.zip`을 내려받아 압축을 풉니다.
2. RunCat Neo 설정에서 **Add Custom Runner**를 누릅니다.
3. `<이름>-frame-0.png`부터 번호 순서대로 프레임을 추가하고 저장합니다.

## 폴더 구조

러너 폴더 안은 [Runner Gallery](https://github.com/runcat-dev/RunnerGallery)의 형식을 따릅니다.

```
<주제>/<이름>/
├── <이름>-frames.zip   # 프레임 PNG 묶음
├── metadata.json       # 작성자, 표시 이름, 태그
└── preview.png         # 움직이는 미리보기 (APNG)
```

## 다시 만들기

프레임은 `tools/` 아래 스크립트로 그립니다. 저장소 루트에서 실행합니다.

```sh
pip install pillow
python3 tools/make_sports.py            # tennis-forehand, tennis-rally, soccer-shootout
python3 tools/make_infinite_stairs.py   # infinite-stairs
python3 tools/make_jump_rope.py         # jump-rope
python3 tools/make_drummer.py           # music/drummer
```
