# Data audit

## Sizes
bdms 12 | outlets 820 | visits 5904 | billing rows 2142

## Outlet codes
duplicate codes in master: 0
visit codes not in master: []
billing codes not in master: []

## Towns
raw spellings: 40 -> normalised: 12
{'coimbatore': 85, 'karur': 81, 'vellore': 80, 'trichy': 73, 'erode': 70, 'salem': 67, 'madurai': 67, 'tirunelveli': 66, 'dindigul': 64, 'chennai': 61, 'tirupur': 55, 'thanjavur': 51}

## Names
blank names: 9 | same name in same town: groups 76 outlets 154

## Status / credit days / type
{'active': 421, 'dormant': 170, 'hold': 79, '': 77, 'inactive': 73}
{'30': 208, '45': 109, '': 108, '30 days': 105, 'COD': 103, '0': 99, '15': 88}
{'General Trade': 444, 'Mobile Specialist': 222, 'Premium Reseller': 111, 'Multi-Yard': 43}

## Phones
blank 57 | not blank but not 10 digits 32 | shared by 2+ outlets 24

## Date formats
onboarded: {'99/99/9999': 423, '9999-99-99': 215, '99-Mon-99': 182}
visit date: {'99/99/9999': 4155, '9999-99-99': 1749}
unparsed visit dates: 0 | range 2026-05-01 to 2026-07-31 | Sunday visits 212

## Coordinates
missing: 108
outside Tamil Nadu box: 0
pairs within 30 m: 20 | outlets involved 40
{'chennai': 4, 'coimbatore': 4, 'dindigul': 2, 'erode': 2, 'karur': 10, 'madurai': 4, 'salem': 6, 'tirunelveli': 4, 'vellore': 4}

## Visit log
blank outlet name 231 | blank check-in 14 | blank duration 811 | blank purpose 534 | blank remarks 2262
check-in before 8am or after 9pm: 31 ['01:10', '02:34', '03:47', '01:24', '03:08', '23:12', '03:19', '02:24']
check-in text shapes: {'99:99': 5890, '': 14}
logged name differs from master: 0
BDM name does not match code: 0
visits outside BDM territory: 286
same BDM+outlet+day repeated rows: 223
same BDM+day+minute at different outlets: 30
duration <=5 min: 478 of 5093
remarks say shop closed/owner away but duration >=20: 392
visits per BDM per day: median 7.0 max 26

## Billing
months: ['2026-02', '2026-03', '2026-04', '2026-05', '2026-06', '2026-07'] | duplicate outlet-month rows 0
zero-unit rows 41 | negative 0 | blank 0
billing outlets per month: {'2026-02': 457, '2026-03': 413, '2026-04': 356, '2026-05': 314, '2026-06': 282, '2026-07': 279}
never billed in 6 months: 328 | billed earlier but none in last 2 months: 200 | billed last month: 279 | down vs previous month: 126

## Effort vs value
                         count     sum  mean
g                                           
billed last month          279  1946.0   7.0
billed prior month only     13    85.0   6.5
gone quiet                 200  1439.0   7.2
never billed               328  2434.0   7.4
