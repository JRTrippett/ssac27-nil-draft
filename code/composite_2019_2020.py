"""
247Sports Composite top 150, HS classes 2019 and 2020.
Source: 247sports.com/season/<year>-basketball/compositerecruitrankings/ pages 1-3,
fetched 2026-08-03. Rank = page sort order = composite national rank. Nothing derived.
"""
C2019 = """James Wiseman .9999|Anthony Edwards .9994|Isaiah Stewart .9992|Cole Anthony .9992|RJ Hampton .9983|Vernon Carey .9982|Scottie Lewis .9973|Jaden McDaniels .9969|Nico Mannion .9967|Tyrese Maxey .9963|Kahlil Whitney .9957|Matthew Hurt .9957|Josh Green .9953|N'Faly Dante .9952|Precious Achiuwa .9950|Jeremiah Robinson-Earl .9948|Bryan Antoine .9939|Trendon Watford .9934|Samuell Williamson .9930|Isaiah Mobley .9924|Tre Mann .9919|Josiah-Jordan James .9913|LaMelo Ball .9912|Keion Brooks .9909|Onyeka Okongwu .9907|Patrick Williams .9906|Armando Bacot .9903|C.J. Walker .9903|Wendell Moore .9898|Trayce Jackson-Davis .9889|Oscar Tshiebwe .9888|Jahmi'us Ramsey .9886|Johnny Juzang .9884|DJ Carton .9880|Will Baker .9879|Isaac Okoro .9871|Cassius Stanley .9870|Boogie Ellis .9868|Rocket Watts .9865|Zeke Nnaji .9854|Jalen Lecque .9846|Addison Patterson .9842|Drew Timme .9829|EJ Liddell .9827|Omar Payne .9818|Kofi Cockburn .9818|De'Vion Harmon .9814|Anton Watson .9812|Zach Harvey .9812|Alonzo Gaffney .9804|Kai Jones .9804|DJ Jeffries .9801|Jalen Wilson .9800|Harlond Beverly .9796|Aidan Igiehon .9794|Casey Morsell .9789|Justin Moore .9785|Lester Quinones .9781|Max Agbonkpolo .9780|Pavel Zakharov .9780|Malik Hall .9775|Romeo Weems .9770|Terry Armstrong .9768|Tristan Enaruna .9763|Santiago Aldama .9759|James Bouknight .9748|Greg Gantt .9743|Kadin Shedrick .9737|Makhi Mitchell .9731|Christian Brown .9730|Eric Dixon .9730|Anthony Harris .9729|Donovan Williams .9725|Isaac Johnson .9717|Symir Torrence .9713|P.J. Fuller .9712|Balsa Koprivica .9710|Oumar Ballo .9703|Isaiah Wong .9695|RaeQuan Battle .9693|Nah'shon Hyland .9693|David Johnson .9686|Jaykwon Walton .9682|Tre Mitchell .9673|Tray Jackson .9673|Patrick McCaffery .9670|Jaime Jaquez .9659|Marcus Watson .9658|Terrence Shannon Jr. .9652|KyKy Tandy .9652|Jalen Bridges .9649|Akok Akok .9646|Juwan Gary .9640|Dajuan Harris .9633|Chandler Lawson .9613|Chris Ledlum .9605|Brycen Goodine .9596|Isaiah Ihnen .9578|Khalif Battle .9572|Sahvir Wheeler .9570|Josh Nickelberry .9566|Jalen Cone .9561|Toumani Camara .9557|Jaylen Forbes .9555|Jalen Gaffney .9545|Malcolm Dandridge .9521|Tyrell Terry .9509|Robbie Beran .9496|Dontaie Allen .9492|Jaden Shackelford .9488|Cole Bajema .9488|Rylan Jones .9474|Al-Amir Dawes .9474|Damion Baugh .9444|Tyrell Jones .9429|Jaelen House .9417|Franz Wagner .9416|Dahmir Bishop .9410|Jaylin Williams .9401|Elias King .9399|Austin Crowley .9397|Avery Anderson III .9396|Jae'Lyn Withers .9393|Brandon Newman .9393|Chase Hunter .9386|Chris Harris Jr. .9378|Christian Braun .9377|Dereon Seabron .9376|Gerald Drumgoole Jr. .9376|Dylan Disu .9358|Quincy Guerrier .9357|Tre Williams .9357|Zach Freemantle .9349|Qudus Wahab .9341|Issac McBride .9335|Jalen Hill .9334|Kalib Boone .9331|Tyson Etienne .9325|Cashius McNeilly .9323|Kyle Sturdivant .9317|Donta Scott .9314|Tyreek Smith .9313|Emanuel Miller .9312|Ismael Massoud .9307|Jonathan Aku .9305|Martynas Arlauskas .9301|Armaan Franklin .9299|Diante Smith .9290|James Bishop .9287|Luka Sakota .9277"""

C2020 = """Cade Cunningham .9999|Jalen Green .9997|Evan Mobley .9992|Jonathan Kuminga .9990|Brandon Boston Jr. .9984|Ziaire Williams .9983|Scottie Barnes .9979|Terrence Clarke .9971|Moussa Cisse .9968|Greg Brown III .9968|Jalen Suggs .9967|Josh Christopher .9967|Jalen Johnson .9961|Caleb Love .9955|Day'Ron Sharpe .9946|Jaden Springer .9946|Daishen Nix .9944|Makur Maker .9939|Keon Johnson .9932|Isaiah Todd .9924|Bryce Thompson .9923|Walker Kessler .9922|Jeremy Roach .9921|Sharife Cooper .9920|Cameron Thomas .9912|DJ Steward .9911|Khristian Lander .9910|Mark Williams .9909|Marcus Bagley .9891|Isaiah Jackson .9889|Josh Hall .9888|Devin Askew .9886|Adam Miller .9884|Nimari Burnett .9881|Earl Timberlake .9878|Franck Kepnang .9875|Dawson Garcia .9856|Jabri Abdur-Rahim .9854|Lance Ware .9851|Matthew Murrell .9850|Mady Sissoko .9847|Jaemyn Brakefield .9845|Hunter Dickinson .9842|Trey Patterson .9840|Micah Peavy .9834|Moses Moody .9832|Andre Curbelo .9830|Samson Ruzhentsev .9816|Mac Etienne .9814|R.J. Davis .9813|Clifford Omoruyi .9813|Dalen Terry .9811|Andre Jackson .9809|JT Thor .9808|Henry Coleman .9808|MarJon Beauchamp .9802|Alex Fudge .9800|Karim Mane .9798|PJ Hall .9794|Dwon Odom .9793|Kenyon Martin .9784|Josh Primo .9783|KK Robinson .9781|Deivon Smith .9776|Alex Tchikou .9771|Azuolas Tubelis .9771|Jaxson Robinson .9770|Kai Sotto .9769|Puff Johnson .9764|Reece Beekman .9762|Cam'Ron Fletcher .9760|Julian Strawther .9756|Cam Hayes .9732|Dominick Harris .9722|Mwani Wilkinson .9716|Jordan Nesbitt .9713|Rati Andronikashvili .9711|Xavier Foster .9710|Carter Whitt .9710|Jalen Terry .9708|A.J. Hoggard .9704|Hassan Diarra .9703|Corey Walker .9702|Isaiah Cottrell .9701|Adama Sanogo .9696|Ben Gregg .9693|Tramon Mark .9693|Jaylin Williams .9691|Jaden Ivey .9679|Kadary Richmond .9673|Dain Dainja .9672|Caleb Murphy .9671|Keon Edwards .9666|Kerr Kriisa .9665|Matt Cross .9658|Zeb Jackson .9651|K.D. Johnson .9646|Joe Bamisile .9640|John Hugley IV .9637|LJ Cryer .9635|Terrance Williams II .9632|Eric Gaines .9622|Ethan Morton .9617|Rondel Walker .9617|Jordan Geronimo .9611|Justin Lewis .9607|Ben Carlson .9602|Olivier-Maxence Prosper .9582|Jamari Sibley .9563|Lynn Kidd .9559|Pavlo Dziuba .9552|Demarr Langford .9549|C.J. Wilcher .9541|Jabe Mullins .9538|Darius Maddox .9534|Daniel Batcho .9530|Dre Davis .9526|Reese Dixon-Waters .9522|Nique Clifford .9520|Ian Martinez .9494|Jaylen Clark .9459|James Graham .9444|William Jeffress .9442|Davonte Davis .9439|Andrej Jakimovski .9438|Nijel Pack .9437|Chibuzo Agbo .9434|JJ Traynor .9431|Kerwin Walton .9427|Ryan Kalkbrenner .9425|Maxwell Lewis .9420|Jarrett Hensley .9418|Meechie Johnson .9411|Osasere Ighodaro .9406|Keon Ambrose-Hylton .9400|Bennedict Mathurin .9396|Monty Bowser .9394|Tari Eason .9375|Jamal Mashburn Jr. .9374|Shakeel Moore .9374|Colby Jones .9369|Max Murrell .9365|Eugene Brown III .9359|David Jones .9347|Woody Newton .9327|Niels Lane .9324|Chris Moore .9318|Josh Taylor .9309|Ty Berry .9306|Carlos Rosario .9305"""


def parse(blob, year):
    out = []
    for i, item in enumerate(blob.split("|")):
        name, score = item.rsplit(" ", 1)
        out.append((name.strip(), year, i + 1, float("0" + score)))
    return out

RECRUITS_2019 = parse(C2019, 2019)
RECRUITS_2020 = parse(C2020, 2020)

# Recruit-name -> draft-name aliases found by fuzzy review (see build_4cohort.py output)
ALIASES = {
    "nahshon hyland": "bones hyland",
    "santiago aldama": "santi aldama",
    "cameron thomas": "cam thomas",
    "kenyon martin": "kj martin",
    "josh primo": "joshua primo",
    "osasere ighodaro": "oso ighodaro",
    # Nov 12, 2026: Jeenathan Williams (2018 #124, Buffalo) is listed as Nate Williams.
    # He played 5 games for Portland in April 2023. The hand-verified file had him as N.
    "jeenathan williams": "nate williams",
}

# Same-name collisions confirmed as different people (Nov 12, 2026). A recruit listed
# here must not inherit the other player's draft pick or NBA appearance.
#   Jaylin Williams (2019 #119) is the Auburn forward, undrafted 2024, no NBA games.
#     The Arkansas/OKC Jaylin Williams is the 2020 #88 recruit.
#   Malachi Smith (2021 #146) is the Dayton/UConn guard. The B-Ref Malachi Smith
#     (Wright State, Chattanooga, Gonzaga) is an older player.
NOT_THE_DRAFTED_PLAYER = {("jaylin williams", 2019)}
NOT_THE_NBA_PLAYER = {("jaylin williams", 2019), ("malachi smith", 2021)}

if __name__ == "__main__":
    for yr, rows in [(2019, RECRUITS_2019), (2020, RECRUITS_2020)]:
        s = [r[3] for r in rows]
        ties = {}
        for v in s:
            ties[v] = ties.get(v, 0) + 1
        print("%d: n=%d  range %.4f-%.4f  distinct=%d  largest_tie=%d  monotone=%s  ranks_ok=%s"
              % (yr, len(rows), min(s), max(s), len(set(s)), max(ties.values()),
                 all(s[i] >= s[i + 1] for i in range(len(s) - 1)),
                 [r[2] for r in rows] == list(range(1, 151))))
