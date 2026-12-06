---
title: "Metal Fatigue 컴봇 부품 스펙표"
tags: [metal-fatigue, combot, specs]
---

# Metal Fatigue 컴봇 부품 스펙표

> [!info] 데이터 출처 및 항목 기준
> - 원본 게임 `TBD/objinfo.tbd` (`CUnitParams`, 268B×3세력), `techtree.tbd`, `TBD/structuresX~Z.tbd`에서 직접 추출
> - **이미지**: 헤도스 부품을 제외한 모든 부품은 **림텍 / 밀애그로 / 뉴로파** 3개 팩션 아이콘(2배 업스케일 98×98)을 순서대로 기재
> - **K / E**: **K** = 물리(Kinetic), **E** = 에너지(Energy)
> - **방어 (K/E)**: 물리·에너지 피해 감소율(`%`)
> - **공격력 (K/E)**: 주 무장 1회 물리·에너지 피해
> - **공속(초)**: 공격 주기(초). 주먹류 등 기본 근접 무기는 `1.00`초
> - **사거리**: `√(+0x24)` 기준 게임 내 거리 단위
> - **이동속도**: 다리는 기본 속도(`+`), 몸체·팔은 장착 시 속도 페널티(`-`)
> - **무게**: 부품 질량 (근력 다리는 무게 감속 보정 계수 `0.5` 적용)

## 몸체 (Torso) (13종)

|                                                           이미지 (림텍 / 밀애그로 / 뉴로파)                                                           |   세력    |   구분    |         부품명 (영문)          |  금액  |  체력  | 방어 (K/E)  | 공격력 (K/E) | 공속(초) |  사거리   | 이동속도 | 무게  | 특수 능력                                       |
| :---------------------------------------------------------------------------------------------------------------------------------------: | :-----: | :-----: | :-----------------------: | :--: | :--: | :-------: | :-------: | :---: | :----: | :--: | :-: | :------------------------------------------ |
|           ![[images/rimtech/BasicTorso.png\|98]] ![[images/milagro/BasicTorso.png\|98]] ![[images/neuropa/BasicTorso.png\|98]]            |   공통    |    -    |  **기본 몸체** (BasicTorso)   | 400  | 179  |  5% / 5%  |     -     |   -   |   -    | -4.5 | 60  | 시야 100                                      |
|    ![[images/rimtech/TracerFireTorso.png\|98]] ![[images/milagro/TracerFireTorso.png\|98]] ![[images/neuropa/TracerFireTorso.png\|98]]    |   림텍    |   원거리   |   **추적탄** (TracerFire)    | 475  | 146  | 3% / 12%  |  10 / 62  | 4.00  |  100   | -4.5 | 125 | 대공 가능, 시야 100                               |
|       ![[images/rimtech/GRPCammoTorso.png\|98]] ![[images/milagro/GRPCammoTorso.png\|98]] ![[images/neuropa/GRPCammoTorso.png\|98]]       |   림텍    |    -    |    **은폐장** (AreaCloak)    | 650  |  81  |  7% / 2%  |     -     |   -   | 64(은폐) | -5.0 | 100 | 주변 아군 은폐(반경 64), 시야 93                      |
|    ![[images/rimtech/SelfRepairTorso.png\|98]] ![[images/milagro/SelfRepairTorso.png\|98]] ![[images/neuropa/SelfRepairTorso.png\|98]]    |   림텍    |    -    |  **자가 수리** (SelfRepair)   | 800  | 188  | 15% / 5%  |     -     |   -   |   -    | -6.0 | 60  | 자가 체력 회복, 시야 100                            |
|           ![[images/rimtech/ReconTorso.png\|98]] ![[images/milagro/ReconTorso.png\|98]] ![[images/neuropa/ReconTorso.png\|98]]            |  밀애그로   |    -    |      **탐지** (Recon)       | 500  | 163  |  0% / 8%  |     -     |   -   |   -    | -3.5 | 100 | 은폐 탐지, 시야 148, 절단 +10%                      |
|             ![[images/rimtech/FlakTorso.png\|98]] ![[images/milagro/FlakTorso.png\|98]] ![[images/neuropa/FlakTorso.png\|98]]             |  밀애그로   |   원거리   |      **대공포** (Flak)       | 650  | 175  | 3% / 12%  |  62 / 10  | 4.00  |   90   | -4.5 | 75  | 대공 가능, 시야 95                                |
|       ![[images/rimtech/HowitzerTorso.png\|98]] ![[images/milagro/HowitzerTorso.png\|98]] ![[images/neuropa/HowitzerTorso.png\|98]]       |  밀애그로   |   원거리   |    **곡사포** (Howitzer)     | 1200 |  40  |  2% / 7%  |  90 / 20  | 20.00 |  500   | -6.5 | 125 | 초장거리 포격, 시야 85                              |
| ![[images/rimtech/DrunkMissileTorso.png\|98]] ![[images/milagro/DrunkMissileTorso.png\|98]] ![[images/neuropa/DrunkMissileTorso.png\|98]] |   뉴로파   |   원거리   | **미사일 몸체** (MissileTorso) | 650  | 175  |  7% / 2%  |  24 / 8   | 5.00  |  120   | -5.0 | 85  | 대공 가능, 시야 100                               |
|    ![[images/rimtech/ForceFieldTorso.png\|98]] ![[images/milagro/ForceFieldTorso.png\|98]] ![[images/neuropa/ForceFieldTorso.png\|98]]    |   뉴로파   |    -    |    **역장** (ForceField)    | 650  | 140  | 5% / 10%  |     -     | 12.00 |   -    | -4.0 | 60  | 에너지 방어막 전개(쿨 12초), 시야 95                    |
|              ![[images/rimtech/EMPTorso.png\|98]] ![[images/milagro/EMPTorso.png\|98]] ![[images/neuropa/EMPTorso.png\|98]]               |   뉴로파   | 근거리(범위) |      **EMP** (E M P)      | 700  | 188  |  0% / 8%  |  10 / 25  | 12.00 |   39   | -4.0 | 85  | 주변 EMP 범위 공격, 시야 110                        |
|           ![[images/rimtech/ArmorTorso.png\|98]] ![[images/milagro/ArmorTorso.png\|98]] ![[images/neuropa/ArmorTorso.png\|98]]            |   뉴로파   |    -    |      **장갑** (Armor)       | 850  | 358  | 20% / 10% |     -     |   -   |   -    | -5.5 | 60  | 고체력·고장갑, 시야 85                              |
|        ![[images/rimtech/JetPackTorso.png\|98]] ![[images/milagro/JetPackTorso.png\|98]] ![[images/neuropa/JetPackTorso.png\|98]]         | 림텍/밀애그로 |    -    |     **제트팩** (JetPack)     | 900  |  20  |  2% / 2%  |     -     |   -   |   -    | -3.5 | 60  | 비행·지표↔궤도 이동, 시야 110 (밀애그로: 방어 0%/4%·시야 105) |
|                                               ![[images/hedoth/AlienGenericTorso.png\|98]]                                                |   헤도스   |   원거리   |     **외계 몸체** (Alien)     | 3900 | 1098 | 23% / 23% |  20 / 20  | 2.00  |  120   | -3.5 | 40  | 대공 가능, 시야 105                               |

## 팔 — 근거리 (Melee Arm) (14종)

|                                                        이미지 (림텍 / 밀애그로 / 뉴로파)                                                        |  세력  | 구분  |         부품명 (영문)         |  금액  |  체력  | 방어 (K/E)  | 공격력 (K/E) | 공속(초) | 사거리 | 이동속도 | 무게  | 특수 능력              |
| :---------------------------------------------------------------------------------------------------------------------------------: | :--: | :-: | :----------------------: | :--: | :--: | :-------: | :-------: | :---: | :-: | :--: | :-: | :----------------- |
|     ![[images/rimtech/BasicHandArm.png\|98]] ![[images/milagro/BasicHandArm.png\|98]] ![[images/neuropa/BasicHandArm.png\|98]]      |  공통  | 근거리 |   **기본 팔** (BasicArm)    |  65  | 112  |  7% / 7%  |   5 / 5   | 0.65  |  -  | -0.5 | 30  | 기본 팔 (림텍만 절단 +10%) |
|          ![[images/rimtech/ShieldArm.png\|98]] ![[images/milagro/ShieldArm.png\|98]] ![[images/neuropa/ShieldArm.png\|98]]          |  림텍  | 근거리 |  **키네틱 실드** (K-Shield)   | 150  | 450  | 25% / 5%  |   5 / 5   | 0.75  |  -  | -3.0 | 30  | 물리(K) 방패           |
|  ![[images/rimtech/ElectroGripArm.png\|98]] ![[images/milagro/ElectroGripArm.png\|98]] ![[images/neuropa/ElectroGripArm.png\|98]]   |  림텍  | 근거리 | **전기 충격** (ElectroGrip)  | 220  | 185  | 20% / 12% |  2 / 25   | 1.00  |  -  | -2.0 | 30  | 에너지(E) 근접 공격       |
|     ![[images/rimtech/PowerFistArm.png\|98]] ![[images/milagro/PowerFistArm.png\|98]] ![[images/neuropa/PowerFistArm.png\|98]]      |  림텍  | 근거리 |  **파워 주먹** (Powerfist)   | 375  | 300  | 12% / 20% |  2 / 40   | 1.00  |  -  | -2.0 | 30  | 에너지(E) 강타, 절단 +10% |
|  ![[images/rimtech/RotaryBladeArm.png\|98]] ![[images/milagro/RotaryBladeArm.png\|98]] ![[images/neuropa/RotaryBladeArm.png\|98]]   |  림텍  | 근거리 | **회전 칼날** (Electroblade) | 500  | 320  | 15% / 3%  |  12 / 45  | 0.75  |  -  | -2.5 | 40  | 고속 에너지(E) 절단       |
|              ![[images/rimtech/AxeArm.png\|98]] ![[images/milagro/AxeArm.png\|98]] ![[images/neuropa/AxeArm.png\|98]]               | 밀애그로 | 근거리 |       **도끼** (Axe)       | 200  | 204  | 17% / 25% |  30 / 2   | 0.75  |  -  | -4.0 | 40  | 물리(K) 근접 공격        |
|     ![[images/rimtech/BladeFistArm.png\|98]] ![[images/milagro/BladeFistArm.png\|98]] ![[images/neuropa/BladeFistArm.png\|98]]      | 밀애그로 | 근거리 |  **칼날 주먹** (BladeFist)   | 375  | 300  | 13% / 20% |  40 / 2   | 1.00  |  -  | -2.0 | 30  | 물리(K) 강타, 절단 +10%  |
|    ![[images/rimtech/HammerHandArm.png\|98]] ![[images/milagro/HammerHandArm.png\|98]] ![[images/neuropa/HammerHandArm.png\|98]]    | 밀애그로 | 근거리 |     **망치** (Hammer)      | 700  | 338  | 12% / 20% |  62 / 7   | 1.00  |  -  | -4.0 | 60  | 물리(K) 중타           |
| ![[images/rimtech/EnergyShieldArm.png\|98]] ![[images/milagro/EnergyShieldArm.png\|98]] ![[images/neuropa/EnergyShieldArm.png\|98]] | 뉴로파  | 근거리 |  **파워 실드** (PwrShield)   | 150  | 450  | 5% / 25%  |   5 / 5   | 0.75  |  -  | -2.5 | 30  | 에너지(E) 방패          |
|  ![[images/rimtech/KatanaSwordArm.png\|98]] ![[images/milagro/KatanaSwordArm.png\|98]] ![[images/neuropa/KatanaSwordArm.png\|98]]   | 뉴로파  | 근거리 |     **카타나** (Katana)     | 200  | 173  | 20% / 13% |  20 / 5   | 0.75  |  -  | -2.0 | 40  | 물리(K) 근접 공격        |
|    ![[images/rimtech/LaserSwordArm.png\|98]] ![[images/milagro/LaserSwordArm.png\|98]] ![[images/neuropa/LaserSwordArm.png\|98]]    | 뉴로파  | 근거리 |  **레이저 검** (LaserSword)  | 325  | 224  | 12% / 20% |  5 / 35   | 0.75  |  -  | -1.5 | 40  | 에너지(E) 근접 공격       |
|     ![[images/rimtech/ArmorFistArm.png\|98]] ![[images/milagro/ArmorFistArm.png\|98]] ![[images/neuropa/ArmorFistArm.png\|98]]      | 뉴로파  | 근거리 |  **장갑 주먹** (Armorfist)   | 375  | 300  | 13% / 20% |  40 / 2   | 1.00  |  -  | -2.0 | 30  | 물리(K) 강타, 절단 +10%  |
|                                               ![[images/hedoth/MultiClawArm.png\|98]]                                               | 헤도스  | 근거리 |  **다중 발톱** (MultiClaw)   | 1700 | 195  | 20% / 20% |  90 / 90  | 2.50  |  -  | -1.5 | 60  | 최상위 K+E 동시 타격      |
|                                             ![[images/hedoth/AlienGenericArm.png\|98]]                                              | 헤도스  | 근거리 |     **외계 팔** (Alien)     | 3900 | 1107 | 23% / 23% |  37 / 30  | 1.00  |  -  | -1.0 | 20  | 헤도스 기본 팔           |

## 팔 — 원거리 (Ranged Arm) (8종)

|                                                           이미지 (림텍 / 밀애그로 / 뉴로파)                                                           |  세력  | 구분  |        부품명 (영문)         |  금액  | 체력  | 방어 (K/E)  | 공격력 (K/E) | 공속(초) | 사거리 | 이동속도 | 무게  | 특수 능력         |
| :---------------------------------------------------------------------------------------------------------------------------------------: | :--: | :-: | :---------------------: | :--: | :-: | :-------: | :-------: | :---: | :-: | :--: | :-: | :------------ |
|    ![[images/rimtech/PlasmaCannonArm.png\|98]] ![[images/milagro/PlasmaCannonArm.png\|98]] ![[images/neuropa/PlasmaCannonArm.png\|98]]    |  림텍  | 원거리 | **플라스마 건** (PlasmaGun)  | 225  | 139 |  7% / 2%  |  2 / 20   | 4.00  | 150 | -3.0 | 60  | 대공 가능         |
| ![[images/rimtech/HomingMissilesArm.png\|98]] ![[images/milagro/HomingMissilesArm.png\|98]] ![[images/neuropa/HomingMissilesArm.png\|98]] |  림텍  | 원거리 |    **유도탄** (Homing)     | 370  | 140 | 10% / 5%  |  7 / 33   | 4.00  | 170 | -3.0 | 50  | 유도·대공 가능      |
|     ![[images/rimtech/SniperLaserArm.png\|98]] ![[images/milagro/SniperLaserArm.png\|98]] ![[images/neuropa/SniperLaserArm.png\|98]]      |  림텍  | 원거리 | **저격 레이저** (SniperBeam) | 1340 | 125 |  9% / 3%  | 30 / 100  | 15.00 | 400 | -2.0 | 60  | 대공 가능, 시야 +26 |
|     ![[images/rimtech/GattlingGunArm.png\|98]] ![[images/milagro/GattlingGunArm.png\|98]] ![[images/neuropa/GattlingGunArm.png\|98]]      | 밀애그로 | 원거리 |   **개틀링** (Gattling)    | 385  | 145 |  3% / 9%  |  31 / 5   | 3.50  | 100 | -3.0 | 40  | 대공 가능         |
|       ![[images/rimtech/CarpetBombArm.png\|98]] ![[images/milagro/CarpetBombArm.png\|98]] ![[images/neuropa/CarpetBombArm.png\|98]]       | 밀애그로 | 원거리 | **융단 폭격** (Carpetbomb)  | 800  | 181 | 5% / 10%  |   9 / 1   | 4.50  | 135 | -3.5 | 60  | 다탄두 광역 폭격     |
|  ![[images/rimtech/EnergyBlasterArm.png\|98]] ![[images/milagro/EnergyBlasterArm.png\|98]] ![[images/neuropa/EnergyBlasterArm.png\|98]]   | 뉴로파  | 원거리 |  **에너지 건** (EnergyGun)  | 385  | 145 | 5% / 12%  |  5 / 30   | 3.50  | 100 | -2.0 | 40  | 대공 가능         |
|     ![[images/rimtech/LongMissileArm.png\|98]] ![[images/milagro/LongMissileArm.png\|98]] ![[images/neuropa/LongMissileArm.png\|98]]      | 뉴로파  | 원거리 |  **미사일 팔** (MissleArm)  | 1300 | 145 | 10% / 5%  |  70 / 35  | 14.00 | 300 | -3.5 | 50  | 대공 가능         |
|                                                 ![[images/hedoth/ProtoBlastArm.png\|98]]                                                  | 헤도스  | 원거리 | **시험형 대포** (ProtoBlast) | 1700 | 260 | 20% / 20% |  50 / 50  | 5.00  | 130 | -1.5 | 60  | 대공 가능         |

## 다리 (Legs) (16종)

|                                                         이미지 (림텍 / 밀애그로 / 뉴로파)                                                          |  세력  |   구분    |         부품명 (영문)         |  금액  | 체력  | 방어 (K/E)  | 공격력 (K/E) | 공속(초) |   사거리   | 이동속도  | 무게  | 특수 능력                             |
| :------------------------------------------------------------------------------------------------------------------------------------: | :--: | :-----: | :----------------------: | :--: | :-: | :-------: | :-------: | :---: | :-----: | :---: | :-: | :-------------------------------- |
|           ![[images/rimtech/BasicLegs.png\|98]] ![[images/milagro/BasicLegs.png\|98]] ![[images/neuropa/BasicLegs.png\|98]]            |  공통  |    -    |  **기본 다리** (BasicLegs)   | 100  | 114 |  2% / 2%  |     -     |   -   |    -    | +24.0 | 20  | 절단 +5%                            |
|     ![[images/rimtech/HighSpeedLegs.png\|98]] ![[images/milagro/HighSpeedLegs.png\|98]] ![[images/neuropa/HighSpeedLegs.png\|98]]      |  림텍  |    -    |      **속도** (Speed)      | 150  | 100 |  2% / 2%  |     -     |   -   |    -    | +36.0 | 20  | 고속 이동 특화                          |
|           ![[images/rimtech/LaserLegs.png\|98]] ![[images/milagro/LaserLegs.png\|98]] ![[images/neuropa/LaserLegs.png\|98]]            |  림텍  |   원거리   |   **레이저 건** (LaserGun)   | 220  | 130 |  1% / 7%  |  5 / 25   | 3.00  |   85    | +23.0 | 20  | 다리 보조 레이저                         |
|    ![[images/rimtech/PowerPulseLegs.png\|98]] ![[images/milagro/PowerPulseLegs.png\|98]] ![[images/neuropa/PowerPulseLegs.png\|98]]    |  림텍  | 근거리(범위) |   **파워 펄스** (PwrPulse)   | 300  | 114 | 10% / 1%  |  10 / 20  | 13.00 |   39    | +21.0 | 20  | 주변 에너지(E) 충격파                     |
|           ![[images/rimtech/ArmorLegs.png\|98]] ![[images/milagro/ArmorLegs.png\|98]] ![[images/neuropa/ArmorLegs.png\|98]]            |  림텍  |    -    |      **장갑** (Armor)      | 300  | 244 | 20% / 5%  |     -     |   -   |    -    | +19.5 | 20  | 물리(K) 장갑·고체력                      |
|           ![[images/rimtech/SonarLegs.png\|98]] ![[images/milagro/SonarLegs.png\|98]] ![[images/neuropa/SonarLegs.png\|98]]            |  림텍  |    -    |      **소나** (Sonar)      | 350  | 125 |  6% / 0%  |     -     |   -   |    -    | +24.5 | 30  | 지하·은폐 탐지, 시야 +15, 절단 +5%          |
|  ![[images/rimtech/PowerShieldLegs.png\|98]] ![[images/milagro/PowerShieldLegs.png\|98]] ![[images/neuropa/PowerShieldLegs.png\|98]]   | 밀애그로 |    -    |  **파워 실드** (PwrShield)   | 200  | 188 | 5% / 20%  |     -     |   -   |    -    | +19.5 | 35  | 에너지(E) 장갑, 절단 +5%                 |
|       ![[images/rimtech/PowerGunLegs.png\|98]] ![[images/milagro/PowerGunLegs.png\|98]] ![[images/neuropa/PowerGunLegs.png\|98]]       | 밀애그로 |   원거리   |   **파워 건** (PowerGun)    | 230  | 130 |  1% / 7%  |  24 / 4   | 3.75  |   85    | +22.0 | 20  | 다리 보조 기관포                         |
| ![[images/rimtech/HighStrengthLegs.png\|98]] ![[images/milagro/HighStrengthLegs.png\|98]] ![[images/neuropa/HighStrengthLegs.png\|98]] | 밀애그로 |    -    |    **근력** (Strength)     | 275  | 188 | 10% / 10% |     -     |   -   |    -    | +44.0 | 20  | 무게 감속 보정 계수 0.5 (중장비 적재 특화)       |
|          ![[images/rimtech/SteadyLegs.png\|98]] ![[images/milagro/SteadyLegs.png\|98]] ![[images/neuropa/SteadyLegs.png\|98]]          | 밀애그로 |    -    |     **안정화** (Steady)     | 500  | 238 | 8% / 12%  |     -     |   -   |    -    | +24.0 | 20  | 적 부품 절단 확률 강화(+10%)               |
| ![[images/rimtech/DrunkMissileLegs.png\|98]] ![[images/milagro/DrunkMissileLegs.png\|98]] ![[images/neuropa/DrunkMissileLegs.png\|98]] | 뉴로파  |   원거리   | **미사일 다리** (MissileLegs) | 225  | 119 |  4% / 1%  |  24 / 8   | 5.00  |   100   | +21.0 | 20  | 다리 보조 미사일                         |
|           ![[images/rimtech/ReconLegs.png\|98]] ![[images/milagro/ReconLegs.png\|98]] ![[images/neuropa/ReconLegs.png\|98]]            | 뉴로파  |    -    |      **탐지** (Recon)      | 225  | 81  |  5% / 0%  |     -     |   -   |    -    | +24.5 | 30  | 은폐 탐지, 시야 148, 절단 +5%             |
|    ![[images/rimtech/BlastPulseLegs.png\|98]] ![[images/milagro/BlastPulseLegs.png\|98]] ![[images/neuropa/BlastPulseLegs.png\|98]]    | 뉴로파  | 근거리(범위) |  **폭발 펄스** (Blastpulse)  | 300  | 114 | 10% / 1%  |  20 / 4   | 13.00 |   39    | +21.0 | 20  | 주변 물리(K) 충격파                      |
|    ![[images/rimtech/HTHupgradeLegs.png\|98]] ![[images/milagro/HTHupgradeLegs.png\|98]] ![[images/neuropa/HTHupgradeLegs.png\|98]]    | 뉴로파  |   근거리   |  **근접 강화** (HTHupgrade)  | 475  | 114 |  3% / 3%  |  15 / 15  | 1.00  |    -    | +22.0 | 25  | 모든 근접 무기 피해 증가(K+15/E+15), 절단 +5% |
|        ![[images/rimtech/JumpJetLegs.png\|98]] ![[images/milagro/JumpJetLegs.png\|98]] ![[images/neuropa/JumpJetLegs.png\|98]]         | 뉴로파  |    -    |   **제트부츠** (Jetboots)    | 500  | 20  |  2% / 2%  |     -     | 2.00  | 100(점프) | +20.0 | 25  | 비행·지표↔궤도 이동(점프 쿨 2초)              |
|                                              ![[images/hedoth/AlienGenericLegs.png\|98]]                                               | 헤도스  |    -    |    **외계 다리** (Alien)     | 3900 | 879 | 23% / 23% |     -     |   -   |    -    | +20.0 | 20  | 시야 +7                             |
