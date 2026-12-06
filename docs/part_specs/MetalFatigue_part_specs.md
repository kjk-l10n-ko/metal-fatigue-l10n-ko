---
title: "Metal Fatigue 컴봇 부품 스펙표"
tags: [metal-fatigue, combot, specs]
---

# Metal Fatigue 컴봇 부품 스펙표

> [!info] 데이터 출처 및 항목 기준
> - 원본 게임 `TBD/objinfo.tbd` (`CUnitParams`, 268B×3세력), `techtree.tbd`, `TBD/structuresX~Z.tbd`에서 직접 추출
> - **정렬 기준**: 세력(`공통 → 림텍 → 밀애그로 → 뉴로파 → 복합 → 헤도스`) → 금액 → 영문명
> - **이미지**: 헤도스 부품을 제외한 모든 부품은 **림텍 / 밀애그로 / 뉴로파** 3개 팩션 아이콘(96×96)을 순서대로 기재
> - **K / E**: **K** = 물리(Kinetic), **E** = 에너지(Energy)
> - **방어 (K/E)**: 물리·에너지 피해 감소율(`%`)
> - **공격력 (K/E)**: 주 무장 1회 물리·에너지 피해
> - **근접 백업 (K/E)**: 원거리 무장이 근접전 시 가하는 타격 피해(`+0x34`/`+0x38`)
> - **명중률**: 무기 명중 확률(`+0x3C`)
> - **공속(초)**: 공격 주기(초). 주먹류 등 기본 근접 무기는 `1.00`초
> - **사거리**: `√(+0x24)` 기준 게임 내 거리 단위
> - **이동속도**: 다리는 기본 속도(`+`), 몸체·팔은 장착 시 속도 페널티(`-`)
> - **무게**: 부품 질량 (근력 다리는 무게 감속 보정 계수 `0.5` 적용)
> - **시야**: 몸체·탐지 다리 기본 시야 또는 추가 시야 보너스(`+0x14`)

## 몸체 (Torso) (13종)

|                                                                    이미지                                                                    |     세력     |         부품명<br>(영문)          |  금액  |  체력  | 방어<br>(K/E) | 공격력<br>(K/E) | 공속<br>(초) |  사거리   | 이동속도 | 무게  | 시야  | 특수 능력             |
| :---------------------------------------------------------------------------------------------------------------------------------------: | :--------: | :--------------------------: | :--: | :--: | :---------: | :----------: | :-------: | :----: | :--: | :-: | :-: | :---------------- |
|           ![[images/rimtech/BasicTorso.png\|98]] ![[images/milagro/BasicTorso.png\|98]] ![[images/neuropa/BasicTorso.png\|98]]            |     공통     |  **기본 몸체**<br>(BasicTorso)   | 400  | 179  |  5%<br>5%   |      -       |     -     |   -    | -4.5 | 60  | 100 | -                 |
| ![[images/rimtech/DrunkMissileTorso.png\|98]] ![[images/milagro/DrunkMissileTorso.png\|98]] ![[images/neuropa/DrunkMissileTorso.png\|98]] |     림텍     | **미사일 몸체**<br>(MissileTorso) | 650  | 175  |  7%<br>2%   |   24<br>8    |   5.00    |  120   | -5.0 | 85  | 100 | 대공 가능             |
|    ![[images/rimtech/ForceFieldTorso.png\|98]] ![[images/milagro/ForceFieldTorso.png\|98]] ![[images/neuropa/ForceFieldTorso.png\|98]]    |     림텍     |    **역장**<br>(ForceField)    | 650  | 140  |  5%<br>10%  |      -       |   12.00   |   -    | -4.0 | 60  | 95  | 에너지 방어막 전개(쿨 12초) |
|              ![[images/rimtech/EMPTorso.png\|98]] ![[images/milagro/EMPTorso.png\|98]] ![[images/neuropa/EMPTorso.png\|98]]               |     림텍     |      **EMP**<br>(E M P)      | 700  | 188  |  0%<br>8%   |   10<br>25   |   12.00   |   39   | -4.0 | 85  | 110 | 주변 EMP 범위 공격      |
|           ![[images/rimtech/ArmorTorso.png\|98]] ![[images/milagro/ArmorTorso.png\|98]] ![[images/neuropa/ArmorTorso.png\|98]]            |     림텍     |      **장갑**<br>(Armor)       | 850  | 358  | 20%<br>10%  |      -       |     -     |   -    | -5.5 | 60  | 85  | 고체력·고장갑           |
|           ![[images/rimtech/ReconTorso.png\|98]] ![[images/milagro/ReconTorso.png\|98]] ![[images/neuropa/ReconTorso.png\|98]]            |    밀애그로    |      **탐지**<br>(Recon)       | 500  | 163  |  0%<br>8%   |      -       |     -     |   -    | -3.5 | 100 | 148 | 은폐 탐지, 절단 +10%    |
|             ![[images/rimtech/FlakTorso.png\|98]] ![[images/milagro/FlakTorso.png\|98]] ![[images/neuropa/FlakTorso.png\|98]]             |    밀애그로    |      **대공포**<br>(Flak)       | 650  | 175  |  3%<br>12%  |   62<br>10   |   4.00    |   90   | -4.5 | 75  | 95  | 대공 가능             |
|       ![[images/rimtech/HowitzerTorso.png\|98]] ![[images/milagro/HowitzerTorso.png\|98]] ![[images/neuropa/HowitzerTorso.png\|98]]       |    밀애그로    |    **곡사포**<br>(Howitzer)     | 1200 |  40  |  2%<br>7%   |   90<br>20   |   20.00   |  500   | -6.5 | 125 | 85  | 초장거리 포격           |
|    ![[images/rimtech/TracerFireTorso.png\|98]] ![[images/milagro/TracerFireTorso.png\|98]] ![[images/neuropa/TracerFireTorso.png\|98]]    |    뉴로파     |   **추적탄**<br>(TracerFire)    | 475  | 146  |  3%<br>12%  |   10<br>62   |   4.00    |  100   | -4.5 | 125 | 100 | 대공 가능             |
|       ![[images/rimtech/GRPCammoTorso.png\|98]] ![[images/milagro/GRPCammoTorso.png\|98]] ![[images/neuropa/GRPCammoTorso.png\|98]]       |    뉴로파     |    **은폐장**<br>(AreaCloak)    | 650  |  81  |  7%<br>2%   |      -       |     -     | 64(은폐) | -5.0 | 100 | 93  | 주변 아군 은폐(반경 64)   |
|    ![[images/rimtech/SelfRepairTorso.png\|98]] ![[images/milagro/SelfRepairTorso.png\|98]] ![[images/neuropa/SelfRepairTorso.png\|98]]    |    뉴로파     |  **자가 수리**<br>(SelfRepair)   | 800  | 188  |  15%<br>5%  |      -       |     -     |   -    | -6.0 | 60  | 100 | 자가 체력 회복          |
|                                                 ![[images/rimtech/JetPackTorso.png\|98]]                                                  | 림텍<br>(잠김) |     **제트팩**<br>(JetPack)     | 900  |  20  |  2%<br>2%   |      -       |     -     |   -    | -3.5 | 60  | 110 | 비행                |
|                                                 ![[images/milagro/JetPackTorso.png\|98]]                                                  |    밀애그로    |     **제트팩**<br>(JetPack)     | 900  |  20  |  0%<br>4%   |      -       |     -     |   -    | -3.5 | 60  | 105 | 비행                |
|                                                 ![[images/neuropa/JetPackTorso.png\|98]]                                                  |    뉴로파     |     **제트팩**<br>(JetPack)     | 900  |  20  |  4%<br>0%   |      -       |     -     |   -    | -3.5 | 60  | 120 | 비행                |
|                                               ![[images/hedoth/AlienGenericTorso.png\|98]]                                                |    헤도스     |     **외계 몸체**<br>(Alien)     | 3900 | 1098 | 23%<br>23%  |   20<br>20   |   2.00    |  120   | -3.5 | 40  | 105 | 대공 가능             |

## 팔 — 근거리 (Melee Arm) (14종)

|                                                                 이미지                                                                 |     세력      |         부품명<br>(영문)         |  금액  |  체력  | 방어<br>(K/E) | 공격력<br>(K/E) | 명중률 | 공속<br>(초) | 이동속도 | 무게  | 특수 능력              |
| :---------------------------------------------------------------------------------------------------------------------------------: | :---------: | :-------------------------: | :--: | :--: | :---------: | :----------: | :-: | :-------: | :--: | :-: | :----------------- |
|                                              ![[images/rimtech/BasicHandArm.png\|98]]                                               |     림텍      |   **기본 팔**<br>(BasicArm)    |  65  | 112  |  7%<br>7%   |    5<br>5    | 90% |   0.65    | -0.5 | 30  | 기본 팔, 절단 +10%      |
|                          ![[images/milagro/BasicHandArm.png\|98]] ![[images/neuropa/BasicHandArm.png\|98]]                          | 밀애그로<br>뉴로파 |   **기본 팔**<br>(BasicArm)    |  65  | 112  |  7%<br>7%   |    5<br>5    | 90% |   0.65    | -0.5 | 30  | 기본 팔               |
| ![[images/rimtech/EnergyShieldArm.png\|98]] ![[images/milagro/EnergyShieldArm.png\|98]] ![[images/neuropa/EnergyShieldArm.png\|98]] |     림텍      |  **파워 실드**<br>(PwrShield)   | 150  | 450  |  5%<br>25%  |    5<br>5    | 80% |   0.75    | -2.5 | 30  | 에너지(E) 방패          |
|  ![[images/rimtech/KatanaSwordArm.png\|98]] ![[images/milagro/KatanaSwordArm.png\|98]] ![[images/neuropa/KatanaSwordArm.png\|98]]   |     림텍      |     **카타나**<br>(Katana)     | 200  | 173  | 20%<br>13%  |   20<br>5    | 80% |   0.75    | -2.0 | 40  | 물리(K) 근접 공격        |
|    ![[images/rimtech/LaserSwordArm.png\|98]] ![[images/milagro/LaserSwordArm.png\|98]] ![[images/neuropa/LaserSwordArm.png\|98]]    |     림텍      |  **레이저 검**<br>(LaserSword)  | 325  | 224  | 12%<br>20%  |   5<br>35    | 80% |   0.75    | -1.5 | 40  | 에너지(E) 근접 공격       |
|     ![[images/rimtech/ArmorFistArm.png\|98]] ![[images/milagro/ArmorFistArm.png\|98]] ![[images/neuropa/ArmorFistArm.png\|98]]      |     림텍      |  **장갑 주먹**<br>(Armorfist)   | 375  | 300  | 13%<br>20%  |   40<br>2    | 90% |   1.00    | -2.0 | 30  | 물리(K) 강타, 절단 +10%  |
|              ![[images/rimtech/AxeArm.png\|98]] ![[images/milagro/AxeArm.png\|98]] ![[images/neuropa/AxeArm.png\|98]]               |    밀애그로     |       **도끼**<br>(Axe)       | 200  | 204  | 17%<br>25%  |   30<br>2    | 80% |   0.75    | -4.0 | 40  | 물리(K) 근접 공격        |
|                          ![[images/milagro/BladeFistArm.png\|98]] ![[images/neuropa/BladeFistArm.png\|98]]                          |    밀애그로     |  **칼날 주먹**<br>(BladeFist)   | 375  | 300  | 13%<br>20%  |   40<br>2    | 90% |   1.00    | -2.0 | 30  | 물리(K) 강타, 절단 +10%  |
|                                              ![[images/rimtech/BladeFistArm.png\|98]]                                               | 림텍<br>(잠김)  |  **칼날 주먹**<br>(BladeFist)   | 375  | 300  | 13%<br>20%  |   37<br>2    | 90% |   1.00    | -2.0 | 30  | 물리(K) 강타, 절단 +10%  |
|    ![[images/rimtech/HammerHandArm.png\|98]] ![[images/milagro/HammerHandArm.png\|98]] ![[images/neuropa/HammerHandArm.png\|98]]    |    밀애그로     |     **망치**<br>(Hammer)      | 700  | 338  | 12%<br>20%  |   62<br>7    | 70% |   1.00    | -4.0 | 60  | 물리(K) 중타           |
|          ![[images/rimtech/ShieldArm.png\|98]] ![[images/milagro/ShieldArm.png\|98]] ![[images/neuropa/ShieldArm.png\|98]]          |     뉴로파     |  **키네틱 실드**<br>(K-Shield)   | 150  | 450  |  25%<br>5%  |    5<br>5    | 80% |   0.75    | -3.0 | 30  | 물리(K) 방패           |
|  ![[images/rimtech/ElectroGripArm.png\|98]] ![[images/milagro/ElectroGripArm.png\|98]] ![[images/neuropa/ElectroGripArm.png\|98]]   |     뉴로파     | **전기 충격**<br>(ElectroGrip)  | 220  | 185  | 20%<br>12%  |   2<br>25    | 80% |   1.00    | -2.0 | 30  | 에너지(E) 근접 공격       |
|     ![[images/rimtech/PowerFistArm.png\|98]] ![[images/milagro/PowerFistArm.png\|98]] ![[images/neuropa/PowerFistArm.png\|98]]      |     뉴로파     |  **파워 주먹**<br>(Powerfist)   | 375  | 300  | 12%<br>20%  |   2<br>40    | 90% |   1.00    | -2.0 | 30  | 에너지(E) 강타, 절단 +10% |
|  ![[images/rimtech/RotaryBladeArm.png\|98]] ![[images/milagro/RotaryBladeArm.png\|98]] ![[images/neuropa/RotaryBladeArm.png\|98]]   |     뉴로파     | **회전 칼날**<br>(Electroblade) | 500  | 320  |  15%<br>3%  |   12<br>45   | 90% |   0.75    | -2.5 | 40  | 고속 에너지(E) 절단       |
|                                               ![[images/hedoth/MultiClawArm.png\|98]]                                               |     헤도스     |  **다중 발톱**<br>(MultiClaw)   | 1700 | 195  | 20%<br>20%  |   90<br>90   | 90% |   2.50    | -1.5 | 60  | 최상위 K+E 동시 타격      |
|                                             ![[images/hedoth/AlienGenericArm.png\|98]]                                              |     헤도스     |     **외계 팔**<br>(Alien)     | 3900 | 1107 | 23%<br>23%  |   37<br>30   |  -  |   1.00    | -1.0 | 20  | 헤도스 기본 팔           |

## 팔 — 원거리 (Ranged Arm) (8종)

|                                                                    이미지                                                                    |  세력  |        부품명<br>(영문)         |  금액  | 체력  | 방어<br>(K/E) | 공격력<br>(K/E) | 근접 백업<br>(K/E) | 명중률 | 공속<br>(초) | 사거리 | 이동속도 | 무게  | 시야  | 특수 능력          |
| :---------------------------------------------------------------------------------------------------------------------------------------: | :--: | :------------------------: | :--: | :-: | :---------: | :----------: | :------------: | :-: | :-------: | :-: | :--: | :-: | :-: | :------------- |
|  ![[images/rimtech/EnergyBlasterArm.png\|98]] ![[images/milagro/EnergyBlasterArm.png\|98]] ![[images/neuropa/EnergyBlasterArm.png\|98]]   |  림텍  |  **에너지 건**<br>(EnergyGun)  | 385  | 145 |  5%<br>12%  |   5<br>30    |     5<br>5     | 90% |   3.50    | 100 | -2.0 | 40  |  -  | 대공 가능          |
|     ![[images/rimtech/LongMissileArm.png\|98]] ![[images/milagro/LongMissileArm.png\|98]] ![[images/neuropa/LongMissileArm.png\|98]]      |  림텍  |  **미사일 팔**<br>(MissleArm)  | 1300 | 145 |  10%<br>5%  |   70<br>35   |     5<br>5     | 90% |   14.00   | 300 | -3.5 | 50  |  -  | 장거리 미사일, 대공 가능 |
|     ![[images/rimtech/GattlingGunArm.png\|98]] ![[images/milagro/GattlingGunArm.png\|98]] ![[images/neuropa/GattlingGunArm.png\|98]]      | 밀애그로 |   **개틀링**<br>(Gattling)    | 385  | 145 |  3%<br>9%   |   31<br>5    |     5<br>5     | 80% |   3.50    | 100 | -3.0 | 40  |  -  | 대공 가능          |
|       ![[images/rimtech/CarpetBombArm.png\|98]] ![[images/milagro/CarpetBombArm.png\|98]] ![[images/neuropa/CarpetBombArm.png\|98]]       | 밀애그로 | **융단 폭격**<br>(Carpetbomb)  | 800  | 181 |  5%<br>10%  |    9<br>1    |     5<br>5     | 90% |   4.50    | 135 | -3.5 | 60  |  -  | 다탄두 광역 폭격      |
|    ![[images/rimtech/PlasmaCannonArm.png\|98]] ![[images/milagro/PlasmaCannonArm.png\|98]] ![[images/neuropa/PlasmaCannonArm.png\|98]]    | 뉴로파  | **플라스마 건**<br>(PlasmaGun)  | 225  | 139 |  7%<br>2%   |   2<br>20    |     7<br>2     | 90% |   4.00    | 150 | -3.0 | 60  |  -  | 대공 가능          |
| ![[images/rimtech/HomingMissilesArm.png\|98]] ![[images/milagro/HomingMissilesArm.png\|98]] ![[images/neuropa/HomingMissilesArm.png\|98]] | 뉴로파  |    **유도탄**<br>(Homing)     | 370  | 140 |  10%<br>5%  |   7<br>33    |     5<br>5     | 90% |   4.00    | 170 | -3.0 | 50  |  -  | 유도·대공 가능       |
|     ![[images/rimtech/SniperLaserArm.png\|98]] ![[images/milagro/SniperLaserArm.png\|98]] ![[images/neuropa/SniperLaserArm.png\|98]]      | 뉴로파  | **저격 레이저**<br>(SniperBeam) | 1340 | 125 |  9%<br>3%   |  30<br>100   |     5<br>5     | 95% |   15.00   | 400 | -2.0 | 60  | +26 | 초장거리 저격, 대공 가능 |
|                                                 ![[images/hedoth/ProtoBlastArm.png\|98]]                                                  | 헤도스  | **시험형 대포**<br>(ProtoBlast) | 1700 | 260 | 20%<br>20%  |   50<br>50   |    30<br>30    | 90% |   5.00    | 130 | -1.5 | 60  |  -  | 대공 가능          |

## 다리 (Legs) (16종)

| 이미지 | 세력 | 부품명<br>(영문) | 금액 | 체력 | 방어<br>(K/E) | 공격력<br>(K/E) | 명중률 | 공속<br>(초) | 사거리 | 이동속도 | 무게 | 시야 | 특수 능력 |
| :------------------------------------------------------------------------------------------------------------------------------------: | :--: | :-----------------------: | :--: | :-: | :----------: | :-----------: | :-: | :-------: | :-----: | :---: | :-: | :-: | :-------------------------------- |
| ![[images/rimtech/BasicLegs.png\|98]] ![[images/milagro/BasicLegs.png\|98]] ![[images/neuropa/BasicLegs.png\|98]] | 공통 | **기본 다리**<br>(BasicLegs) | 100 | 114 | 2%<br>2% | - | - | - | - | +24.0 | 20 | - | 절단 +5% |
| ![[images/rimtech/DrunkMissileLegs.png\|98]] ![[images/milagro/DrunkMissileLegs.png\|98]] ![[images/neuropa/DrunkMissileLegs.png\|98]] | 림텍 | **미사일 다리**<br>(MissileLegs) | 225 | 119 | 4%<br>1% | 24<br>8 | 45% | 5.00 | 100 | +21.0 | 20 | - | 다리 보조 미사일 |
| ![[images/rimtech/ReconLegs.png\|98]] ![[images/milagro/ReconLegs.png\|98]] ![[images/neuropa/ReconLegs.png\|98]] | 림텍 | **탐지**<br>(Recon) | 225 | 81 | 5%<br>0% | - | - | - | - | +24.5 | 30 | 148 | 은폐 탐지, 절단 +5% |
| ![[images/rimtech/BlastPulseLegs.png\|98]] ![[images/milagro/BlastPulseLegs.png\|98]] ![[images/neuropa/BlastPulseLegs.png\|98]] | 림텍 | **폭발 펄스**<br>(Blastpulse) | 300 | 114 | 10%<br>1% | 20<br>4 | - | 13.00 | 39 | +21.0 | 20 | - | 주변 물리(K) 충격파 |
| ![[images/rimtech/HTHupgradeLegs.png\|98]] ![[images/milagro/HTHupgradeLegs.png\|98]] ![[images/neuropa/HTHupgradeLegs.png\|98]] | 림텍 | **근접 강화**<br>(HTHupgrade) | 475 | 114 | 3%<br>3% | 15<br>15 | - | 1.00 | - | +22.0 | 25 | - | 모든 근접 무기 피해 증가(K+15/E+15), 절단 +5% |
| ![[images/rimtech/JumpJetLegs.png\|98]] ![[images/milagro/JumpJetLegs.png\|98]] ![[images/neuropa/JumpJetLegs.png\|98]] | 림텍 | **제트부츠**<br>(Jetboots) | 500 | 20 | 2%<br>2% | - | - | 2.00 | 100(점프) | +20.0 | 25 | - | 비행 (점프 쿨 2초) |
| ![[images/rimtech/PowerShieldLegs.png\|98]] ![[images/milagro/PowerShieldLegs.png\|98]] ![[images/neuropa/PowerShieldLegs.png\|98]] | 밀애그로 | **파워 실드**<br>(PwrShield) | 200 | 188 | 5%<br>20% | - | - | - | - | +19.5 | 35 | - | 에너지(E) 장갑, 절단 +5% |
| ![[images/rimtech/PowerGunLegs.png\|98]] ![[images/milagro/PowerGunLegs.png\|98]] ![[images/neuropa/PowerGunLegs.png\|98]] | 밀애그로 | **파워 건**<br>(PowerGun) | 230 | 130 | 1%<br>7% | 24<br>4 | 80% | 3.75 | 85 | +22.0 | 20 | - | 다리 보조 기관포 |
| ![[images/rimtech/HighStrengthLegs.png\|98]] ![[images/milagro/HighStrengthLegs.png\|98]] ![[images/neuropa/HighStrengthLegs.png\|98]] | 밀애그로 | **근력**<br>(Strength) | 275 | 188 | 10%<br>10% | - | - | - | - | +44.0 | 20 | - | 무게 감속 보정 계수 0.5 (중장비 적재 특화) |
| ![[images/rimtech/SteadyLegs.png\|98]] ![[images/milagro/SteadyLegs.png\|98]] ![[images/neuropa/SteadyLegs.png\|98]] | 밀애그로 | **안정화**<br>(Steady) | 500 | 238 | 8%<br>12% | - | - | - | - | +24.0 | 20 | - | 적 부품 절단 확률 강화(+10%), 고체력 |
| ![[images/rimtech/HighSpeedLegs.png\|98]] ![[images/milagro/HighSpeedLegs.png\|98]] ![[images/neuropa/HighSpeedLegs.png\|98]] | 뉴로파 | **속도**<br>(Speed) | 150 | 100 | 2%<br>2% | - | - | - | - | +36.0 | 20 | - | 고속 이동 특화 |
| ![[images/rimtech/LaserLegs.png\|98]] ![[images/milagro/LaserLegs.png\|98]] ![[images/neuropa/LaserLegs.png\|98]] | 뉴로파 | **레이저 건**<br>(LaserGun) | 220 | 130 | 1%<br>7% | 5<br>25 | 75% | 3.00 | 85 | +23.0 | 20 | - | 다리 보조 레이저 |
| ![[images/rimtech/PowerPulseLegs.png\|98]] ![[images/milagro/PowerPulseLegs.png\|98]] ![[images/neuropa/PowerPulseLegs.png\|98]] | 뉴로파 | **파워 펄스**<br>(PwrPulse) | 300 | 114 | 10%<br>1% | 10<br>20 | - | 13.00 | 39 | +21.0 | 20 | - | 주변 에너지(E) 충격파 |
| ![[images/rimtech/ArmorLegs.png\|98]] ![[images/milagro/ArmorLegs.png\|98]] ![[images/neuropa/ArmorLegs.png\|98]] | 뉴로파 | **장갑**<br>(Armor) | 300 | 244 | 20%<br>5% | - | - | - | - | +19.5 | 20 | - | 물리(K) 장갑·고체력 |
| ![[images/rimtech/SonarLegs.png\|98]] ![[images/milagro/SonarLegs.png\|98]] ![[images/neuropa/SonarLegs.png\|98]] | 뉴로파 | **소나**<br>(Sonar) | 350 | 125 | 6%<br>0% | - | - | - | - | +24.5 | 30 | +15 | 지하·은폐 탐지, 절단 +5% |
| ![[images/hedoth/AlienGenericLegs.png\|98]] | 헤도스 | **외계 다리**<br>(Alien) | 3900 | 879 | 23%<br>23% | - | - | - | - | +20.0 | 20 | +7 | - |
