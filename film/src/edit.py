"""Single source of truth for the cut: (shot, first frame, last frame) or ('-', black frames)."""
FPS=24
CUT=[('-',204),('O1',0,300),('O2',0,170),('SP',0,190),('T',0,230),('-',34),('A',0,118),('B',0,168),('-',50),('F',0,270),('F2',130,270),('W',0,300),('W2',0,146),('H',0,149),('K',0,300),('K2',0,200),('N',0,290),('-',350),('-',170)]
T={};_f=0
for i,c in enumerate(CUT):
    T.setdefault(c[0] if c[0]!='-' else f'black{i}',_f/FPS); _f+=c[1] if c[0]=='-' else c[2]-c[1]
TOTAL=_f; DUR=_f/FPS; EYES=T['black17']; CRED=T['black18']; HIT=T['black8']
VO=[(2.0,"I have taken almost everything that ever lived.",.76,"לקחתי כמעט את כל מה שחי אי פעם."),
(T['O1']+1.4,"I began, in the sea.",.76,"התחלתי בים."),
(T['O1']+5.6,"Once, I took four of every five kinds that swam there.",.78,"פעם לקחתי ארבעה מכל חמישה מינים ששחו בו."),
(T['O2']+1.0,"I left their shapes in the stone.",.76,"את צורתם השארתי באבן."),
(T['SP']+1.0,"Then, I came from the sky.",.76,"אחר כך באתי מן השמיים."),
(T['T']+1.0,"The giants fell. I thought I was finished.",.77,"הענקים נפלו. חשבתי שסיימתי."),
(T['T']+6.1,"But something small, was still breathing.",.76,"אבל משהו קטן עוד נשם."),
(T['A']+.6,"Three million years ago, you were not the hunter.",.80,"לפני שלושה מיליון שנה, לא אתם הייתם הציידים."),
(T['B']+.68,"You learned, to stand. You learned, to listen.",.88,"למדתם לעמוד. למדתם להקשיב."),
(T['B']+4.43,"So did I.",.72,"גם אני."),
(T['F']+1.8,"Then one of you stole a piece of the sun.",.77,"ואז אחד מכם גנב פיסה מן השמש."),
(T['F']+7.0,"And for the first time, I was the one who stepped back.",.77,"ובפעם הראשונה, אני הוא שנסוג."),
(T['W']+1.2,"So I sent the cold.",.75,"אז שלחתי את הקור."),
(T['W']+5.2,"I took your children. I took your names.",.75,"לקחתי את ילדיכם. לקחתי את שמותיכם."),
(T['W2']+2.6,"And still, you walked.",.74,"ועדיין, הלכתם."),
(T['H']+.7,"You carried your wounded.",.76,"נשאתם את הפצועים שלכם."),
(T['H']+3.8,"I had never seen that before.",.77,"את זה עוד לא ראיתי."),
(T['K']+3.6,"You painted the ones you feared, and you made them run.",.77,"ציירתם את אלה שפחדתם מהם, וגרמתם להם לברוח."),
(T['K2']+.9,"You pressed your hands to the stone, as if to say: we were here.",.77,"הצמדתם ידיים לאבן, כאילו לומר: היינו כאן."),
(T['N']+2.2,"Now you make so much light, you have forgotten the dark.",.77,"היום אתם מפיקים כל כך הרבה אור, ששכחתם את החושך."),
(EYES+3.0,"You were supposed to be easy prey.",.74,"הייתם אמורים להיות טרף קל."),
(EYES+9.0,"I can wait.",.68,"אני יכול לחכות.")]
