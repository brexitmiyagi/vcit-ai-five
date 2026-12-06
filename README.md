# vcit-ai-five

Data and code behind my Seeking Alpha piece on VCIT, December 2026 ("VCIT Is A Hold Until Someone Wins The Fed Argument").

The short version. I rate VCIT a HOLD against Treasuries of the same duration. Its ~1.05 points of extra yield looks like fair pay for the credit, not a bargain, and against cash the call comes down to whether the Fed or the Treasury curve is right about rates. Inside the fund, phone and cable bonds moved as much as the AI names this autumn. I scored the Fed's projections against the curve since 2012 and professional forecasters against the curve since 1981. Everything is below, dead ends included.

## How to run it

Python 3 with pandas, numpy and scipy. Every script finds its files relative to itself, so you can run them from anywhere. The data they need is already in `data/`. To pull it fresh:

1. `python scripts/fetch_data.py` downloads the N-PORT filings, the FRED series and Vanguard's 31 Oct holdings list. Put your own name and email in the SEC user agent first.
2. `python scripts/parse_nport.py` turns the N-PORT XML into one holdings table.
3. `python scripts/add_vanguard_month.py` adds Vanguard's 31 Oct list in the same shape. Six Alphabet bonds have no maturity in Vanguard's file, so I fill them from the fund's own N-PORT by CUSIP.
4. `python scripts/holding_spreads.py` works out a yield for every bond from its market value, par, coupon and maturity, and a spread against the Treasury curve that day.

After that, run whichever script backs the number you want to check (list below).

The two big tables, `data/nport_holdings.csv.gz` and `data/holding_spreads.csv.gz`, are gzipped to fit GitHub's upload limit. pandas reads and writes them as they are.

## Which script gives which number in the piece

- 96 bp at the end of May 2026, 117.6 bp at the end of October, right on the median of VCIT's quarter-ends since 2019: `vcit_spread_history.py`
- Same bonds, Aug to Oct: AI five 36 bonds +37 bp, wireless +36, cable +62, SpaceX two bonds +100 (197 to 296), towers +7, rest of the fund +8 (103 to 111). Skydance first held at 31 Oct, about 306 bp: `connectivity_bonds.py`
- Dealers: 1-5 year net position $6.6bn on 25 Nov (99th percentile since 2019), 5-10 years near zero: `dealer_positions.py`
- Oracle recovery 60% if no new leases have started, 26% if all are counted in full; the five cases and their ranges; what a default costs VCIT, 0.35% to 0.80% for those two cases and 0.26% to 1.07% across all five: `oracle_recovery.py`
- Baa over the 10-year 152 bp on 3 Dec, 6th percentile since 1986 (4th against the 20-year): `long_history_base_rate.py` and `credit_gauge.py`
- VCSH / VCIT / VGIT carry on 31 Oct: VCIT 1.05 points over a 5.9-year Treasury at 4.75%, about 18 bp of widening a year (21 bp with roll-down), VCSH 0.78 points and about 29 bp: `carry_by_fund.py`
- Roll-down measured inside each issuer, 4.0 bp per year of maturity against 6.8 bp across the fund: `rolldown_same_issuer.py`
- 0.65 bp of VCIT spread per 1 bp of Baa (2019-2026): `long_history_base_rate.py`
- 12 calendar years since 1987 starting within 30 bp of today, cushion used up in 6, median excess return about zero; the scatter chart data is `results/chart_base_rate_scatter.csv`: `base_rate_by_regime.py`
- Fed dots vs the curve, 13 year-ends since 2013: curve closer in 6, both off about 0.9 points; September gap 4.84% vs 4.125%: `dots_vs_market.py`, then `scorecard_test.py`
- Survey of Professional Forecasters since 1981: curve biased high, forecasters closer about two times in three when the curve sat 25 bp+ above them (69 surveys, about 17 independent); 13 Nov survey 4.09% vs 4.85% on the curve: `forecasters_vs_curve.py`
- The split: forecasters closer only 29% when rates rose; 74% in hiking cycles known at the time (19 surveys, about five episodes): `forecasters_split.py`
- $7.61tn of bills in November, clean bill premium about 15 bp since July against a usual -5 bp, SOFR about 1 bp over fed funds in 2026, curve still about 0.6 points over the dots without the premium: `bill_glut.py` and `scorecard_test.py`
- Kim-Wright term premium 0.87 on 27 Nov, 56th percentile since 1990 and 91st since 2008; 7-year vs 1-year by starting reading: `term_premium_kw.py`
- 2018 -1.75% and 2022 -14.05% at NAV; VCIT's own yield 2.45% going into 2022 and 6.02% at the end of October: `cushions_and_tails.py`
- VCIT minus VGIT over 12 months within 2 points of its +1.96 median 68% of the time since 2019 (call 1): `vcit_vs_vgit_history.py`

## Sources

- Links used in the piece: Oracle bondholder suit (247 Wall St, 3 Dec 2026); Oracle CDS record (MarketScreener); SpaceX wireless plans and carrier bonds (Bloomberg, 9 Oct 2026); Skydance 8-K, 6 Oct 2026, on EDGAR; Fitch on the first-lien notes (TheWrap); NY Fed primary dealer statistics; Fed SEP, 16 Sep 2026; Philadelphia Fed SPF median forecasts; Treasury Monthly Statement of the Public Debt (FiscalData); FRED BAA10Y, DBAA, DGS1-DGS30, SOFR, THREEFYTP10.

- VCIT N-PORT filings, Vanguard Scottsdale Funds, CIK 1021882, series S000026863: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001021882&type=NPORT-P
- Vanguard VCIT holdings, yield and characteristics: https://investor.vanguard.com/investment-products/etfs/profile/vcit
- FRED: DBAA, DGS1 to DGS30, BAMLC0A0CM, BAMLH0A1HYBBEY: https://fred.stlouisfed.org/
- Reuters on record IG issuance (via Kitco), 6 Nov 2026: https://www.kitco.com/news/off-the-wire/2026-11-06/big-tech-drives-us-corporate-bond-sales-annual-record-high-data-shows
- FTSE Russell on hyperscalers in bond indices, 29 Oct 2026: https://www.lseg.com/en/insights/ftse-russell/ais-borrowing-boom-what-it-means-for-bond-indices

- Oracle 10-Q for the quarter to 31 Aug 2026: https://www.sec.gov/Archives/edgar/data/1341439/000119312526389274/orcl-20260831.htm
- Oracle XBRL via SEC companyconcept API: https://data.sec.gov/api/xbrl/companyconcept/CIK0001341439/us-gaap/NetCashProvidedByUsedInOperatingActivities.json

- SEC Form N-PORT data sets (bulk, every registered fund): https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets
- Bond Fund of America N-PORT, 30 Jun 2026, the tie-out check: https://www.sec.gov/Archives/edgar/data/13075/000119312526371082/
- Bloomberg US Credit Index methodology (middle of Moody's, S&P, Fitch): https://assets.bbhub.io/professional/sites/27/US-Credit-Index.pdf
- VanEck ANGL Q3 2026 review (ICE HY and fallen angel index sizes at 30 Sep): https://www.vaneck.com/us/en/blogs/income-investing/angl-longer-term-yields-pressure-q3-returns-but-yields-reach-the-80th-percentile/

- Company 10-Qs: Oracle (Aug 2026), Microsoft, Alphabet, Amazon, Meta (Sep 2026), on EDGAR
- Fed Financial Stability Report, 13 Nov 2026: https://www.federalreserve.gov/publications/files/financial-stability-report-20261113.pdf
- DTCC CDS Top 15 report, week ending 27 Mar 2026: https://www.dtcc.com/-/media/Files/Downloads/Data-Services/dtccdata/CDS-Top-15-Report-Quarterly-Apr-2026.pdf
- 11 U.S.C. 502(b)(6): https://www.law.cornell.edu/uscode/text/11/502
- NAIC Purposes and Procedures Manual, Dec 2025 (second-lowest rating rule): https://secure.in.gov/idoi/files/Purposes-and-Procedures-Dec-2025.pdf
- Chicago Fed, AI tail risk for banks, Feb 2026: https://www.chicagofed.org/-/media/publications/chicago-fed-insights/2026/ai-tail-risk-for-banks.pdf

- Nvidia 10-Q, 26 Jul 2026, and Q3 FY27 CFO commentary (8-K, 17 Nov 2026), on EDGAR
- CoreWeave 10-Q, 30 Sep 2026, on EDGAR


## Earlier tests (an early draft rated it BUY)

16. `python scripts/oracle_recovery.py`: Oracle default recovery for the notes under three legal cases for its $288bn of unstarted leases (none started 65%, all capped by 502(b)(6) 54%, all counted in full 28%), the full assumption grid (capped case 34% to 90%, median 59%), and fair CDS at 54% recovery (295bp vs 384.87bp quoted).
17. `python scripts/issuer_curves.py`: yields and spreads for every bond in VCSH, VCIT and VCLT on 31 Oct 2026, Oracle's full curve, and Oracle vs Meta vs Nvidia by maturity bucket.
18. `python scripts/bank_lender_test.py`: named lender banks widened 12.2bp vs 12.3bp for VCIT's other banks (p = 0.23). No difference.
19. `python scripts/vcit_spread_history.py`: VCIT's own spread at all 28 N-PORTs since Nov 2019 plus 31 Oct 2026. Latest 117.6bp, the median.

20. `python scripts/scenarios.py`: five scenarios with probabilities for VCIT, IGIB, LQD, SPIB and VGIT (inputs in `data/peer_etfs.csv`). VCIT 5.87%, VGIT 5.48% probability-weighted.
21. `python scripts/spread_decomposition.py`: VCIT spread May to Oct 2026, +21.2bp, of which AI five +3.6, Nvidia/Broadcom +1.2, rest +16.3 (rounding).
`oracle_recovery.py` now derives the legacy margin (33% to 42%, base 37%) from Oracle's segment margins, adds two keep/reject cases, and prints both readings of the 15% cap.

Things to be careful with, for these: the recovery model's margin, multiple and salvage are my assumptions; the legal cases are my reading, not legal advice (see Pachulski Stang, Nov 2026, and Jones Day, Mar 2026, on 502(b)(6), recharacterisation and guarantor claims). December bond yields and the CDS level are from news reports of Tradeweb and Markit data, not a feed.

## The control test, and why the 24% isn't a finding

implied_recovery_tests.py fits the same credit model to seven issuers on the same day, with a Treasury zero curve bootstrapped from par yields instead of treating par yields as zero rates. Run it with ONLY=Oracle to fit one issuer.

On the 31 October marks Oracle came out at 24%, Meta 24%, Amazon 28%, Charter 28%, Comcast 20%, Verizon 36% and AT&T 4%. On the February, May and August marks Oracle ran 20% to 28%, Meta 20% to 36% and Verizon 32% to 40%. So the method picks up a market-wide pattern in how low-priced bonds trade. It doesn't tell you Oracle's bonds are mispriced, and the piece no longer says it does. Also keep in mind recovery and default odds trade off: at a given price, a higher recovery means higher implied default odds.

## Scenario ranges

scenario_ranges.py draws scenario weights from a Dirichlet centred on my base case (concentration 30) and scales each scenario's moves between 0.5 and 1.5 times, 20,000 draws. VCIT's twelve-month return lands between about 5.2% and 6.5% in eight draws out of ten, VGIT's between about 4.9% and 6.1%. VCIT beat VGIT in 86% of draws. The breakeven yield rise over twelve months is about 101 bp for VCIT and 102 bp for VGIT.

## The two cushions, the market-wide tail and the hiking years (earlier draft)

cushions_and_tails.py prints the numbers in the "What you're paid" section. VCIT yields 1.27 points over a one-year bill (4.71% on 3 Dec), which covers about 22 bp of yield rise, and 1.10 points over VGIT, which covers about 19 bp of spread widening. VGIT over the bill is only 0.17 points, so against cash this is mostly a credit decision.

From VCIT's own quarter-end spreads, 24 overlapping twelve-month periods since Nov 2019: the spread widened by more than 19 bp in 4, all ending in 2022. Back to the Aug 2022 level (178.5 bp) costs about 3.6%, seven months of yield; back to the May 2020 high (195.6 bp) about 4.6%, nine months.

Calendar-year returns at NAV come from the bar chart in Vanguard's 30 June 2026 summary prospectus (2018 -1.75%, 2022 -14.05%). I checked 2022 by compounding the monthly returns VCIT's share class (C000080855) reports in its N-PORT filings, which also gives -14.05%.

## Sector spreads, dealers and flows

sector_spreads.py splits VCIT's May to October widening by sector. N-PORT has no sector field, so I tag issuers by name with the keyword lists in the script. They're rough; change them and rerun. AI names widened about 69 bp, telecom and media about 61 bp, energy about 6 bp. The fund total from this file is 117.3 bp against 117.6 bp in vcit_spread_history.py, from slightly different bond filters.

data/nyfed/ has the New York Fed's weekly primary dealer net positions in investment-grade corporate bonds (keys PDPOSCSBND-G13C, -G5L10C, -G10C), pulled from markets.newyorkfed.org/api/pd/get/<key>.json. results/monthly_flows.csv has VCIT's fund-level sales and redemptions from N-PORT.

data/fred2/ has the FRED pulls for this version: bills and Treasuries, ICE OAS by rating, the Fed's target upper bound and the Kim-Wright term premium.

## About the scenario ranges

The ranges are probability-weighted returns under 20,000 variations of my own weights and move sizes. They are not the odds of an outcome. In the single scenario where the Fed does more than priced, VCIT returns about 2.4%, below a one-year bill.

## Long history: is the credit cheap?

long_history_base_rate.py uses Moody's Baa yield over the 10-year Treasury (FRED BAA10Y) since 1986. On 3 Dec 2026 it was 152 bp, the 6th percentile of that history (median 213 bp). VCIT's own spread moves about 0.65 bp per 1 bp of Baa (quarterly changes 2019-2026, correlation 0.83), so VCIT's 17 bp credit cushion is about 26 bp of Baa. Starting within 25 bp of today's level, Baa widened by more than that over the next year 42% of the time, and VCIT's implied excess return over Treasuries averaged about zero (median +0.3 pts). In whole calendar years, 12 of 40. The scaling rests on seven years of VCIT data, so treat it as approximate.

## Why VCIT and not a shorter fund

vehicle_choice.py compares VCIT with VCSH (5.45% SEC yield, 2.7 years, Vanguard) and SPIB (5.71%, 3.99 years, SSGA) against a Treasury curve interpolated from FRED on 3 Dec. Carry over a same-duration Treasury is 0.57, 0.81 and 1.03 points, so roughly the same per year of duration. Counting roll-down (VCIT's bonds show spreads rising about 6.8 bp per year of maturity), VCIT beats VCSH unless yields rise more than about 25 bp in a year, and SPIB unless they rise more than about 27 bp. So choosing VCIT is a rates call.

## Dots versus the curve, since 2012

fetch_sep_tables.py downloads the Fed's Summary of Economic Projections pages (data/sep/). dots_vs_market.py takes the median dot for the end of the following year from each one (computed from the dot table; Dec 2012 from the Fed's projection compilation, Mar 2022 from Table 1 of the PDF), the rate the Treasury bill and 2-year curve implied for the last three months of that year on the SEP date (FRED; CMT yields treated as zero rates, linear interpolation), and the target-range midpoint where it actually ended. Results in results/dots_vs_market.csv.

52 rounds have resolved. Average miss: dots 0.91 points, curve 0.90; the curve was closer 48% of the time. The curve sat 25 bp or more above the dots only twice before 2026 (Jun and Dec 2024), and the dots were closer both times. The 2026 projections show the curve 0.71 to 0.76 points above the dots, the widest on record. Scored provisionally, the curve beat the dots in all four 2025 rounds. Bills carry a premium right now (1-month bill 40 bp over the effective funds rate on 3 Dec, 99th percentile since 2009), which the curve measure doesn't strip out. Run it again after each Fed meeting.

implied_policy_path.py rebuilds the policy path from bill yields on 3 Dec instead of press reports of futures.

credit_gauge.py appends one row to results/credit_gauge.csv each time it runs: VCIT's spread and its percentile since 2019, and Baa over the 10-year and 20-year Treasury with their percentiles since 1986.

## Corrected tests behind the HOLD

scorecard_test.py collapses the dots-versus-curve scorecard to one observation per year-end (13 resolved, 2013-2025), subtracts the 1-month bill premium over fed funds (20-day average before each SEP), and regresses the dots' miss on the curve-minus-dot gap. Slope about 1.3, 95% band about -1.7 to 4.3: the data can't say who to believe. Curve closer in 5 of 13. Today's gap (Sep 2026 SEP) is about 0.71 raw and 0.50 premium-adjusted, wider than any earlier round either way.

rolldown_same_issuer.py measures the spread-curve slope inside each issuer: about 4.0 bp per year of maturity, against 6.8 bp across the whole fund. Roll-down for VCIT is about 0.20 points a year, not 0.33.

base_rate_by_regime.py runs the credit cushion through calendar years since 1987 (no overlap), grouped by hiking, on hold, easing and recession. Carry is VCIT's 5.8% yield to maturity (Vanguard, 31 Oct) minus a 5.9-year Treasury (4.75%), 1.05 points. Starting within 30 bp of today's Baa level, 12 years: cushion used up in 6, median excess return about zero.

Superseded: the overlapping-window numbers in long_history_base_rate.py and the cross-section roll-down in vehicle_choice.py. Both scripts still run; the piece uses the corrected ones.

## Longer record, cleaner premium, calibrated calls

fomc_dates.py parses Fed decision dates (2009-2026) from the Fed's calendar pages; three meetings that span two months are added by hand from the same pages. scorecard_test.py now measures the bill premium only on days with no Fed decision inside the 1-month bill's life (90-day lookback). Clean premium: 0.13 before the Sep 2026 SEP, 0.15 before 3 Dec. Adjusted, the curve sat about 0.58 above the 2027 dot in September. Curve closer in 6 of 13 year-ends; slope about 1.8 (band -1.5 to 5.1). The outcome landed outside the dot-to-curve range in 10 of 13.

forecasters_vs_curve.py uses the Philadelphia Fed's Survey of Professional Forecasters (median 3-month bill, four quarters ahead, data/spf/) since 1981, against the curve's forward rate at survey time (FRED, converted to discount basis) and the realised quarterly average (FRED TB3MS). 176 resolved surveys. Curve level biased high by about 0.76. When the curve sat 25 bp+ above the forecasters (69 surveys), the outcome landed closer to the forecasters 68% of the time. Q4-only regression: slope 1.21 (0.36 to 2.06), intercept -0.78. Most of this sample is the 1981-2021 rally, which flatters anyone who forecast lower. November 2026 survey: forecasters 4.09% for 2027Q4, curve 4.85%.

vcit_vs_vgit_history.py calibrates call 1 from monthly returns in each fund's N-PORT filings (VGIT series S000026860, class C000080846): 73 rolling 12-month windows since 2019, median VCIT minus VGIT +1.96 pts, 68% within 2 pts of that median.

Not used yet: the Philadelphia Fed's "Output Gap and Financial Assumptions from the Board of Governors" data set may extend the Fed side of the scorecard before 2012. I haven't checked what it covers.

## Testing the forecaster caveat

forecasters_split.py splits the 69 surveys where the curve sat 25 bp+ above the forecasters (about 17 independent outcomes, since quarterly surveys overlap a four-quarter horizon). By period: 1981-2007, forecasters closer 68% (60 surveys); 2008-2025, 67% (9 surveys). By what happened next: when the bill rate rose over the year, forecasters closer only 29% (28 surveys); when it fell, 95%. By what was known at survey time: in hiking cycles (bill up 50 bp+ over the prior year), forecasters closer 74% (19 surveys, about five episodes); otherwise 66%. So the second call holds on the ex-ante split but is a bet that rates rise less than the curve expects, on a handful of episodes.

## After each Fed meeting

1. Add the meeting date to scripts/fetch_sep_tables.py (9 Dec 2026 is already listed) and run it once the Fed posts the projections.
2. Run dots_vs_market.py, then scorecard_test.py.
3. Refresh data/fred2/ (bill, Treasury and fed funds series) and rerun implied_policy_path.py.
4. Append a row with credit_gauge.py.

## Under the surface: connectivity bonds, Skydance, dealers, bills, term premium

connectivity_bonds.py: wireless carriers, cable, towers, Canadian telecom and SpaceX inside VCIT, bond by bond, May/Aug/Oct 2026. SpaceX widened from 196 to 296 bp alongside the carriers. The group (4.8% of the fund) added about 2.4 bp to VCIT's spread from August to October, against 1.6 bp from the five hyperscalers. Skydance bonds first appear at 31 Oct (0.29%, about 306 bp).

dealer_positions.py: NY Fed primary dealer net positions (long minus short) in IG corporates. 1-5 years peaked at $11.7bn on 23 Sep 2026 (highest since 2019), fell to $3.8bn by 14 Oct, back to $6.6bn on 25 Nov (99th pct). 5-10 years near zero.

bill_glut.py: bills outstanding from Treasury's Monthly Statement of the Public Debt (FiscalData API) against the clean bill premium. $7.61tn of bills at 30 Nov 2026, 23.4% of marketable debt (89th pct since 2009). Clean premium about 15 bp since July against a -5 bp median; correlation with bill share 0.59 since 2016.

term_premium_harvest.py: one-year return on a 7-year Treasury minus the 1-year yield, since 1981. Mean +2.84 pts (1.48 since 2008), positive 65% of the time; +3.49 at surveys where the curve sat 25 bp+ above the forecasters. Mostly a falling-rate sample.

## Term premium, bill premium, same bonds, Skydance

term_premium_kw.py replaces the realised-return measure with the Fed Board's Kim-Wright 10-year term premium (FRED THREEFYTP10, from 1990). 0.87 on 27 Nov 2026: 56th percentile since 1990, 91st since 2008. Sorting monthly starts by the reading, the 7-year Treasury's one-year return over the 1-year yield averaged -0.86 pts in the lowest quarter of readings and +4.94 in the highest; within 0.25 of today, +2.69, positive 66% of the time. Still mostly a falling-rate sample.

bill_glut.py now also tests month-on-month changes, with SOFR minus fed funds as the funding-pressure alternative (2018 on, 91 months). Clean premium change = 3.3 x change in bill share (t 1.8) + 0.38 x change in SOFR-EFFR (t 0.6). The link to bill supply is weak but right-signed; repo isn't the driver (SOFR-EFFR averaged about 1 bp in 2026, 9 bp in November). The 0.59 level correlation in an earlier draft overstated the evidence.

connectivity_bonds.py now matches the same bonds at both dates (issuer, maturity, coupon) and prints both ends for each group: AI five +37 bp, wireless +36, cable +62, SpaceX +100 (two bonds), towers +7, rest of fund +8 (103 to 111 bp), Aug to Oct.

Skydance: VCIT's two holdings (7.55% 2033, 7.90% 2036) are Senior Secured First Lien Notes issued 5 Oct 2026, per Skydance's 8-K filed 6 Oct 2026 (SEC accession 0001104659-26-113913). Fitch rates the first-lien notes BBB- and the company BB, per press reports. S&P's and Moody's ratings on the notes are not verified here.

## Things to be careful with

- My spreads are yield minus an interpolated constant-maturity Treasury, not option-adjusted. Callable bonds and new issues will be a bit off. At fund level it runs about 10 to 20 bp above ICE's published spreads for the 5 to 10 year bucket. I only use it to compare groups.
- Value is the fund's reported market value. I treat it as a clean price.
- The 31 Oct 2026 point comes from Vanguard's website list, not an N-PORT. The next N-PORT (Nov 2026) should land late January.
- The base rates use Moody's Baa long bonds, not VCIT's index. FRED only carries three years of the ICE series now.
- 24 month-ends from a few episodes, overlapping. Treat the +28 and +46 as a range, not a forecast.
- The return grid is linear. No convexity, no roll-down.
- The mark-to-market numbers use each bond's first appearance from Aug 2025 on, so bonds bought between filings get the next filing's price as their starting point. It's a floor on the move, not the fund's real cost.
- Oracle's TTM is FY26 plus Q1 FY27 minus Q1 FY26 (fiscal year ends 31 May). Notes are carrying value, long-term plus current, the same two lines on both dates.
- The ownership data only covers US mutual funds and ETFs. Insurers, pensions, banks and foreign funds aren't in N-PORT. Fund type is tagged by name (index/ETF from the big passive families, high yield/high income by name, everything else active), which is rough. Each fund's latest report in the set, mostly June, some April to August.
- Leases not yet started are undiscounted and not comparable one-for-one with bond balances. The 15% cap is my reading of 502(b)(6) applied to the whole pile as if every lease had started with its full term left. It isn't legal advice, and it depends on which Oracle entity signed each lease and whether a court treats them as leases.
- CDS side: a fund receiving the fixed leg is selling protection. Rows without a fixed leg (mostly equity swaps on Oracle stock in leveraged ETFs) are left out.
- The VGIT comparison ignores the duration gap (4.8 vs 5.9 years).
- Oracle's weight is 1.15% on Vanguard's 31 Oct list and 1.14% in my bond table (rounding and a couple of bonds' market values). The piece uses Vanguard's figure.
- The sections after 'Sources' are the working record, kept in order, including tests and numbers from earlier drafts that the final piece doesn't use.

## Corrections

In the piece, an Oracle default was first put at 0.3% to 1.1% of NAV for the 60% and 26% recovery cases. Those two cases cost about 0.35% and 0.80%; 0.26% to 1.07% is the range across all five cases. oracle_recovery.py now prints the cost case by case.


Two early drafts read the NY Fed dealer series ending in "C" as position levels; they are week-on-week changes. dealer_positions.py uses the levels. Later drafts rated BUY on a roll-down estimate that was flattered by mixing issuers and on overlapping windows; the corrected tests above moved the rating to HOLD. The first December draft read a 24% implied recovery as Oracle-specific. The control test above showed it isn't, so that claim came out.

## Added in early December

22. `python scripts/oracle_implied_recovery.py`: fits a reduced-form credit model to Oracle's 49 bonds (31 Oct marks). Market-implied recovery 24% (bootstrap 20% to 30%); default intensities 3.3% / 4.7% / 7.3% a year; RMSE 0.80 points (1.22 at 40%, 4.63 at 60%).
23. `python scripts/beignet_vs_meta.py`: Meta's Hyperion SPV bond about 183bp vs Meta's own curve about 170bp at 30 Sep: about 12bp for the off-balance-sheet structure.
24. Oracle's 10-Q fair value of notes: $105.7bn on $125.0bn (84.6 cents) at 31 Aug 2026; $114.4bn on $128.1bn (89.3) at 31 May 2026; $81.3bn on $90.3bn (90.0) at 31 May 2025. Quoted from the filings, not computed.
25. VCIT vs IGIB: same AI bonds, different denominator. ICE's index admits 144A-for-life bonds; Bloomberg's only 144A with registration rights. 21.1% of IGIB was in bonds VCIT didn't hold (May 2026 N-PORT).

## Running series (updated each quarter)

- `scripts/ai_debt_holder_tracker.py`: who holds each layer of AI debt in US funds, by manager family. Add each new N-PORT quarter (next set: early January 2027) and rerun.
- `scripts/vcit_spread_history.py`: VCIT's own credit spread at every filing. Drop the new N-PORT XML into `data/nport/` and rerun.
- `oracle_earnings_scorecard.md`: the checklist from the piece with baselines; filled in after each Oracle print.
- `scripts/oracle_implied_recovery.py`: the recovery the market prices into Oracle's own curve. Rerun with new fund marks.
