# 일의 순서 (대표님: "일의 순서를 효율적이게 해라", 2026-12-30)

그림을 그리는 컴퓨터는 한 대다. 막히는 곳은 늘 여기이므로, 컴퓨터가 쉬지 않고 헛그림을 그리지 않게 순서를 짠다.

## 한 편의 순서
1. 대본과 콘티 승인.
2. **나올 친구들의 얼굴을 먼저 끝낸다** (눈 밑, 눈썹 올림, 눈 감음, 입 크게/막 벌림/거의 다묾, 이, 혀). 움직임을 만드는 동안 함께 한다. 부대표 통과 뒤에는 바꾸지 않는다.
3. 회색 움직임, 소리.
4. **고화질 시험 그림**: 얼굴이 가장 크게 나오는 장면마다 한 장, 입이 막 열리는 장, 먼 장면 한 장을 고화질 설정 그대로. 부대표가 보고, 새로 바뀐 얼굴은 대표님께도 이때 보여 드린다.
5. 색 미리보기 → 대표님 승인.
6. 고화질: 승인과 동시에 시작. 가장 위험한 장면부터. 정밀도는 모든 장면 16.
7. 그리는 동안: 썸네일 장면, 제목, 설명, 태그, 저작권 확인을 끝내 둔다. 완성되면 부대표 → 결재함.

## 컴퓨터 차례
1. 대표님이 기다리시는 그림. 2. 지금 편의 고화질. 3. 다음 편을 막고 있는 일. 4. 나머지 시험 그림.
- 대표님이 기다리시는 그림이 있으면 고화질을 바로 멈추고 먼저 그린다.
- 고화질은 한 번에 12분씩, 시험 그림은 한 번에 5분까지 모아서.
- 고화질을 그리는 동안 다음 편은 그림이 필요 없는 일(대본, 콘티, 움직임 계산, 소리, 합치기)을 한다.

## Drawing speed (measured 2026-12-31, film 4 close shot, 16 samples, this 4-core computer)
- Picture size does not matter: 4 frames took 295 s at 720x1280, 286 s at 608x1080, 299 s at 540x960. Never lower the size to save time.
- Time goes with samples (8 samples: about half of 16) and with how much is in the shot.
- One Blender uses under half of the computer. Seconds a frame: one alone 74, **two at once 45**, three at once 51, four at once ran out of memory (about 3.5 GB each). The pictures are pixel-identical.
- So: finals always two at once in one hold of the lock (`AT_ONCE=2` in film 4's `final.py`); previews two at once with few samples.
- We drew one at a time until film 4 because nobody measured. Measure the computer's load before the first final of a new kind.
- After a container restart, Blender may die within 20 s with no message (dmesg: "trap invalid opcode"): the machine has another processor and Mesa's stored shaders are for the old one. Move `~/.cache/mesa_shader_cache` aside and start again. Drawn pictures are safe.

## 2027-01-02 대표님 결정
"제작중인거하고 바로 이거 해줘 중간에 끼워넣어서 화욜까진 해보자": 6편 → **새해 특집** (`storyboards/new_year/`) → 7편. 7편은 회색 고침 직전에서 멈춰 두었다(`redraw_grey.sh` 그대로 실행하면 이어진다).
