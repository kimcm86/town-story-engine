# 캐릭터팀 노하우 (한 줄에 사실 하나)

## 명령
- 빌드: `flock <scratch>/asset_blender.lock blender -b --python tools/kids_3d.py -- <name>` (친구 한 명 3~5분, 잠금 대기는 10~60분).
- 빌드와 렌더는 한 번의 flock 안에 묶어 배경으로 돌린다. 잠금을 건마다 잡으면 대기만 몇 배가 된다.
- 빌드가 도는 동안 tools/kids_3d.py를 고치지 않는다. 친구마다 시작할 때 파일을 다시 읽어 버전이 섞인다.
- 옛 형태 스위치: `K3D_OLD_HANDS=1`(벙어리 손, 옛 팔 길이), `K3D_OLD_MOUTH=1`, `K3D_ARM_FUSED=1`, `NUBI_MUZZLE=wedge`, `NUBI_EARS=bun`, `NUBI_TAIL=stick`.
- 검사: `python3 make_video.py check nubi_ball` 과 `check mellow_race` 가 0이어야 한다.
- BEFORE와 AFTER는 같은 조건으로 찍는다. 관절(`kids3d.JOINTS`)을 한쪽만 켜면 없는 차이가 보인다.

## 되는 값
- 팔 길이 `arm_len=1.08` (nubi, moko, lolo, tali). 나머지 11명은 아직 1.0.
- 손: 손바닥 + 누운 엄지 + 손가락 패드 3개(각도 2, 48, 94도, k=0.022).
- 팔 홈 `ARM_GAP=0.09`: 겨드랑이 아래 몸을 팔 둘레로 살짝 파면 팔 60도에서 겨드랑이 막이 없어진다.
- 어깨 무게 띠: `smoothstep(0.3, 0.7, w_arm)` 로 절반 폭.
- 플랩(귀, 꼬리)에 딸린 지느러미/술은 `prim.flap_of = "Tail"` 로 같은 뼈에 붙인다.
- 친구별 팔 한계: `assets/avatars_classic/arm_limits.json` (측정 도구는 캐릭터팀 scratch의 cheer.py).

## 실패와 이유
- 옷에 팔 무게를 주는 `arm_weights()`: 늘어뜨린 팔 반지름 안에 있는 옆구리 천까지 팔 무게를 받아, 팔을 들면 옷이 찢어졌다. 옷은 팔 무게 0이 맞다.
- 입 가장자리 점을 등치선에 맞추는 방법: 톱니가 더 심해졌다. 되돌림.
- 턱만 내리는 키(0.45 뒤로): 옆모습 혹이 조금 줄 뿐이다. 혹은 벌린 기본형의 아랫입술 자리 자체가 원인이다.
- 혀를 아랫입술 뒤로 옮기기: 거기는 빈 곳이 없어(입 그릇은 얼굴 앞면에서 판다) 혀가 턱 속에 묻혀 사라졌다. 되돌림.
- 벌린 기본형에서 아랫입술과 턱을 뒤로 밀기: 닫힌 입은 덮개 아래에서 벌린 기본형을 쓰므로 닫힌 얼굴의 턱에 홈과 단이 생겼다. 되돌림.
- 닫힌 입 선을 입꼬리 뒤로 늘리기(line_tail): 선이 계단처럼 꺾였다. 되돌림.
- 갈기에 엇갈린 구슬: 뒤에서 꼰 밧줄로 읽힌다.

## 함정
- 팔을 110도 이상 들 때 몸 옆에 큰 풍선이 생기는 것은 무게가 아니라 `blender/kids_joints.py` 의 `use_deform_preserve_volume = True` 때문이다. 끄면 사라진다(그림으로 확인). 캐릭터팀 파일이 아니다.
- "happy" 얼굴은 `blender/kids3d.py` EXPR에서 close=0.3 (살짝 벌린 미소)다. 서 있을 때 입이 벌어져 보이는 이유이고 메시 문제가 아니다. 닫힌 미소는 "neutral", "proud", "shy".
- 닫힌 입 덮개(mouthcap)는 close>=0.97 에서 켜지고 꺼진다. 그 사이는 섞이지 않는다.
- 머리 반폭이 팔 길이와 같아서 대부분의 친구는 두 팔 만세가 머리에 닿는다. 한계표를 본다.
- 숫자 미리보기(prevg.py, Blender 없이)는 형태만 맞다. 입, 무게, 옷은 없다.
