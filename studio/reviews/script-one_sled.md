# 대본 검토서: One Sled, Three Friends

- 짧은 이름: `one_sled` · 대본: `scripts/one_sled.txt` · 장소: `kids_snow_hill` · 등장: tavi(여우), pipo(병아리), miso(고양이)
- 작성: 대본팀 · 2026-12-22 · 상태: **대표님 대본 검토 전** (승인 전에는 목소리·장면 배치를 시작하지 않는다)

## 결론 한 줄
20줄, 124단어, 한 줄 최대 8단어. 지난 편(125단어 = 44.1초)과 비슷해 약 44초로 예상.

## 대본과 우리말 뜻, 장면 메모

| # | English | 우리말 | 화면 |
|---|---|---|---|
| 1 | Whoosh! Tavi slides down the snowy hill! | 쌩! 타비가 눈 언덕을 미끄러져 내려와요! | tavi가 썰매 타고 내려옴 (첫 프레임부터 움직임) |
| 2 | "Again, again!" laughs Tavi. | "또, 또!" 타비가 웃어요. | tavi 가까이, 신난 얼굴 |
| 3 | But there is only one sled. | 그런데 썰매는 하나뿐이에요. | 빨간 썰매 크게, 뒤에 셋 |
| 4 | "My turn!" says Pipo. | "내 차례야!" 피포가 말해요. | pipo 가까이 |
| 5 | "No, my turn!" says Miso. | "아니, 내 차례야!" 미소가 말해요. | miso 가까이 |
| 6 | Pull, pull, pull! Everyone pulls. | 당겨, 당겨, 당겨! 모두 잡아당겨요. | 셋이 썰매를 서로 당김 (넘어지는 친구 없음) |
| 7 | Oops! The sled slides away all by itself! | 어머! 썰매가 혼자 미끄러져 가요! | 빈 썰매 출발, 셋 깜짝 |
| 8 | It slides, slides, slides, right to the snowman. | 쭉, 쭉, 쭉, 눈사람한테까지 가요. | 썰매가 눈사람 앞에 살며시 멈춤 |
| 9 | Now nobody can slide. | 이제 아무도 못 타요. | 셋이 빈 언덕에 서 있음 |
| 10 | Pipo sits down and feels sad. | 피포는 주저앉아 슬퍼해요. | pipo 눈밭에 앉음 |
| 11 | "Sorry, Pipo," says Tavi. "You go first." | "미안해, 피포. 네가 먼저 타." 타비가 말해요. | tavi가 pipo에게 다가감 |
| 12 | They all pull the sled up the hill. | 다 같이 썰매를 언덕 위로 끌어요. | 셋이 같은 방향으로 당김 (6줄과 반대) |
| 13 | Pull, pull, pull! Together, it is easy! | 당겨, 당겨, 당겨! 같이 하니 쉬워요! | 가까이, 웃는 얼굴 |
| 14 | Pipo sits on the sled and looks back. | 피포가 썰매에 앉아 뒤를 돌아봐요. | pipo 썰매에 앉아 뒤돌아봄 |
| 15 | "Look!" says Pipo. "Room for three!" | "봐! 셋이 탈 자리가 있어!" 피포가 말해요. | pipo가 뒷자리를 가리킴 |
| 16 | Squeeze, squeeze, squeeze! One, two, three friends! | 꼭, 꼭, 꼭! 하나, 둘, 셋! | 단어마다 한 명씩 앉음 |
| 17 | Whoosh! They all slide down together! | 쌩! 다 같이 미끄러져 내려와요! | 셋이 탄 썰매 (1줄과 짝) |
| 18 | They stop in soft snow and laugh. | 폭신한 눈에 멈춰서 웃어요. | 눈가루, 웃는 셋 |
| 19 | "Again, again!" they all cheer. | "또, 또!" 모두 외쳐요. | 2줄과 짝, 셋이 점프 |
| 20 | Sharing makes every ride more fun! | 나누면 더 재미있어요! | 셋 가까이 → 1줄로 이어지는 반복 재생 |

## 설계
- 질문 하나: "썰매는 하나, 누가 탈까?" (3줄, 약 6초).
- 따라 말하기: "Pull, pull, pull!" 2번 (싸울 때 → 힘을 모을 때, 뜻이 바뀜), "Again, again!" 2번 (혼자 → 다 같이), "Whoosh!" 2번.
- 반전 두 번: 다투다 썰매를 놓침(7줄), 먼저 타게 된 pipo가 자리를 나눔(15줄 = 75%).
- "순서 지키기"와 "같이 타기"가 둘 다 나옴. 놀림·다침 없음.

## 먼저 만들어야 할 것
1. `sled` 소품: 친구 셋이 꽉 끼어 앉을 자리. 지금 기획서는 두 명 기준이라 자리 3개로 확정 필요.
2. `snowman` 소품.
3. 썰매에 앉은 채 비탈을 함께 내려오는 동작, 썰매 끌기 동작: 엔진에 있는지 확인 못 함 → 영상개발팀 요청.
4. 썰매는 산호 빨강, pipo 옷도 산호색 → 붙어 보일 위험. 썰매 색을 바꾸거나 자리를 앞에 두지 않기.

## 1차 검수 (내용)
- 1회차 (영상검토팀): **수정 필요**. 14·15줄(소리만 들으면 누가 왜 기다리는지 모름), 13줄(어색한 영어), 18줄(land = 떨어진 느낌). 권장: 9줄 더 쉽게. → 모두 반영.
- 화면 조건: 3줄에서 썰매의 긴 빈자리 보이기, 8줄 눈사람 앞에 살며시 멈춤, 11줄 miso도 고개 끄덕여 양보, 1·17줄 앉은 자세와 트인 길.
- 2회차 (영상검토팀): **통과**. 20줄 전체 다시 봄, 고칠 문장 없음. 장면 배치 전 해결: 썰매 자리 3개, 함께 미끄러지기·끌기 동작 확인, 썰매와 pipo 옷 색.
