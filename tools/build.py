"""Builds index.html (Hebrew) and en.html (English) of Avraham Guy Art, books and paintings. Run: python3 tools/build.py
Add a book: put its photo in img/, add an entry to BOOKS. price in shekels, last=True shows "last copies"."""
import re, pathlib, json, html, urllib.parse
ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://hameever.avihaydigital.com/'
IG = 'https://www.instagram.com/avrahamguy.art/'
ORDER = 'https://ig.me/m/avrahamguy.art'   # where the order buttons lead
WA = '972587943647'   # Avraham's WhatsApp, as Avihay gave it. Painting and book orders open there. Empty: they go to Instagram.
LAYOUT = 'shelf'
ART = [["12", 1113, 773], ["30", 1330, 780], ["09", 1157, 773], ["20", 842, 511], ["10", 1143, 772], ["28", 1199, 869], ["16", 1160, 773], ["06", 551, 517], ["17", 1169, 773], ["02", 1170, 585], ["18", 1153, 773], ["08", 1060, 773], ["26", 792, 991], ["13", 1118, 773], ["25", 607, 991], ["19", 786, 773], ["15", 772, 773], ["27", 693, 991], ["07", 1058, 774], ["14", 548, 771], ["21", 522, 773], ["64", 1400, 700], ["05", 677, 991], ["03", 700, 800], ["04", 424, 490], ["31", 1400, 917], ["32", 1400, 1027], ["33", 1400, 1027], ["34", 1400, 878], ["35", 1400, 964], ["36", 1400, 784], ["37", 1165, 1400], ["38", 1400, 1058], ["40", 814, 1400], ["41", 826, 1400], ["42", 1088, 1400], ["43", 1399, 1400], ["45", 977, 1400], ["46", 1400, 928], ["47", 1400, 930], ["48", 919, 1400], ["49", 1400, 968], ["50", 1400, 976], ["51", 1400, 890], ["52", 996, 1400], ["53", 937, 1400], ["54", 1400, 1395], ["55", 1049, 1400], ["56", 1400, 872], ["57", 1013, 1400], ["58", 428, 1400], ["59", 1012, 1400], ["60", 1399, 1400], ["61", 1400, 1385], ["62", 1400, 996], ["63", 1062, 1400], ["65", 1400, 1364], ["66", 1400, 1306], ["67", 1400, 871], ["68", 990, 1400]]
# Painting details by photo number. sizes: (text, price in shekels or None). A painting without an entry shows only its number.
# In the shop each painting is a card (name, size, price) with filters; a size also gives the to-scale wall view.
# '12': dict(he='שם', en='Name', sizes=[('50×70 ס״מ', '50×70 cm', 1000)]),
PAINT = {
 '12': dict(he='חכמי בגדד', en='The Sages of Baghdad', sizes=[('פסיכדלי', 'Psychedelic', None), ('רוחב 1 מטר, גובה 80 ס״מ', '1 m wide, 80 cm high', 4000)]),
 '30': dict(he='טיש חסידי', en='Hasidic Tish', sizes=[('רוחב 1 מטר, גובה 70 ס״מ', '1 m wide, 70 cm high', 3000)]),
 '09': dict(he='הגבהת התורה', en='Raising the Torah', sizes=[('רוחב 80 ס״מ, גובה 60 ס״מ', '80 cm wide, 60 cm high', 3000)]),
 '20': dict(he='קריעת ים סוף', en='The Splitting of the Sea', sizes=[('רוחב 2 מטר, גובה 1.20 מטר', '2 m wide, 1.20 m high', 5000)]),
 '10': dict(he='כותל מערבי', en='The Western Wall', sizes=[('רוחב 1 מטר, גובה 80 ס״מ', '1 m wide, 80 cm high', 3000)]),
 '28': dict(he='תפילה בציבור', en='Praying Together', sizes=[('רוחב 1 מטר, גובה 80 ס״מ', '1 m wide, 80 cm high', 3000)]),
 '16': dict(he='ארמון הצינורות', en='The Palace of Pipes', sizes=[('רוחב 1.5 מטר, גובה 1 מטר', '1.5 m wide, 1 m high', 4000)]),
 '06': dict(he='תפילין ביומכני', en='Biomechanical Tefillin', sizes=[('רוחב 80 ס״מ, גובה 80 ס״מ', '80 cm wide, 80 cm high', 3000)]),
 '17': dict(he='4 עולמות אבי״ע', en='The Four Worlds (ABiYA)', sizes=[('רוחב 1.20 מטר, גובה 80 ס״מ', '1.20 m wide, 80 cm high', 4000)]),
 '02': dict(he='מפעל הצינורות', en='The Pipe Factory', sizes=[('רוחב 2 מטר, גובה 1.20 מטר', '2 m wide, 1.20 m high', 5000)]),
 '18': dict(he='נבואה מהאלף השמיני', en='A Prophecy from the Eighth Millennium', sizes=[('רוחב 1 מטר, גובה 80 ס״מ', '1 m wide, 80 cm high', 4000)]),
 '08': dict(he='בית המקדש', en='The Holy Temple', sizes=[('רוחב 1 מטר, גובה 80 ס״מ', '1 m wide, 80 cm high', 3000)]),
 '26': dict(he='10 ספירות', en='The Ten Sefirot', sizes=[('רוחב 50 ס״מ, גובה 70 ס״מ', '50 cm wide, 70 cm high', 1500)]),
 '13': dict(he='היכל רבנו נחמן מברסלב', en='The Hall of Rabbeinu Nachman of Breslov', sizes=[('רוחב 1 מטר, גובה 80 ס״מ', '1 m wide, 80 cm high', 3000)]),
 '25': dict(he='סוד המזוזה', en='The Secret of the Mezuzah', sizes=[('רוחב 30 ס״מ, גובה 50 ס״מ', '30 cm wide, 50 cm high', 1000)]),
 '19': dict(he='תפילה במפעל', en='Prayer in the Factory', sizes=[('רוחב 50 ס״מ, גובה 50 ס״מ', '50 cm wide, 50 cm high', 2000)]),
 '15': dict(he='סגולה נגד פגעים', en='A Charm Against Harm', sizes=[('רוחב 80 ס״מ, גובה 80 ס״מ', '80 cm wide, 80 cm high', 1500)]),
 '27': dict(he='תיבת בראשית', en='The Word Bereshit', sizes=[('רוחב 30 ס״מ, גובה 50 ס״מ', '30 cm wide, 50 cm high', 1000)]),
 '07': dict(he='אדם אור', en='Man of Light', sizes=[('רוחב 1.5 מטר, גובה 90 ס״מ', '1.5 m wide, 90 cm high', 4000)]),
 '14': dict(he='אדם אור מתפלל', en='Man of Light, Praying', sizes=[('רוחב 60 ס״מ, גובה 1 מטר', '60 cm wide, 1 m high', 3000)]),
 '21': dict(he='צינורות השפע', en='Pipes of Abundance', sizes=[('רוחב 50 ס״מ, גובה 80 ס״מ', '50 cm wide, 80 cm high', 3000)]),
 '64': dict(he='גזעים וברזלים', en='Trunks and Iron', sizes=[('רוחב 2 מטר, גובה 1 מטר', '2 m wide, 1 m high', 5000)]),
 '05': dict(he='דף תלמוד, מסכת ברכות, הדף הראשון', en='A Page of Talmud: Tractate Berakhot, the First Page', sizes=[('רוחב 70 ס״מ, גובה 1 מטר', '70 cm wide, 1 m high', 3000)]),
 '03': dict(he='אדם אור בקירוב', en='Man of Light, Close Up', sizes=[('רוחב 80 ס״מ, גובה 80 ס״מ', '80 cm wide, 80 cm high', 2000)]),
 '04': dict(he='חלל הצמצום', en='The Space of Tzimtzum', sizes=[('רוחב 50 ס״מ, גובה 50 ס״מ', '50 cm wide, 50 cm high', 1000)]),
 # est=True: name, size and price are our estimates. After Avraham checks one, fix it and delete est=True (this also removes the note on its page).
 '31': dict(he='מפל השפע', en='Waterfall of Abundance', est=True, sizes=[('רוחב 1.20 מטר, גובה 80 ס״מ', '1.20 m wide, 80 cm high', 4000)]),
 '32': dict(he='מכונת הצבעים', en='The Color Machine', est=True, sizes=[('רוחב 80 ס״מ, גובה 60 ס״מ', '80 cm wide, 60 cm high', 3000)]),
 '33': dict(he='לב המכונה', en='Heart of the Machine', est=True, sizes=[('רוחב 80 ס״מ, גובה 60 ס״מ', '80 cm wide, 60 cm high', 3000)]),
 '34': dict(he='המפעל באופק', en='The Factory on the Horizon', est=True, sizes=[('רוחב 1 מטר, גובה 60 ס״מ', '1 m wide, 60 cm high', 3000)]),
 '35': dict(he='מפרץ הספירות', en='Bay of the Sefirot', est=True, sizes=[('רוחב 1 מטר, גובה 70 ס״מ', '1 m wide, 70 cm high', 3000)]),
 '36': dict(he='הגל', en='The Wave', est=True, sizes=[('רוחב 90 ס״מ, גובה 50 ס״מ', '90 cm wide, 50 cm high', 2500)]),
 '37': dict(he='היושב במדבר', en='Seated in the Desert', est=True, sizes=[('רוחב 50 ס״מ, גובה 60 ס״מ', '50 cm wide, 60 cm high', 1500)]),
 '38': dict(he='מרכבה על שפת הים', en='Chariot by the Sea', est=True, sizes=[('רוחב 80 ס״מ, גובה 60 ס״מ', '80 cm wide, 60 cm high', 3000)]),
 '40': dict(he='עמוד החשמל', en='The Electric Pole', est=True, sizes=[('רוחב 60 ס״מ, גובה 1 מטר', '60 cm wide, 1 m high', 3000)]),
 '41': dict(he='עשר המכות', en='The Ten Plagues', est=True, sizes=[('רוחב 60 ס״מ, גובה 1 מטר', '60 cm wide, 1 m high', 3000)]),
 '42': dict(he='היכל הספירות', en='Hall of the Sefirot', est=True, sizes=[('רוחב 70 ס״מ, גובה 90 ס״מ', '70 cm wide, 90 cm high', 3000)]),
 '43': dict(he='תפילה בסערה', en='Prayer in the Storm', est=True, sizes=[('רוחב 80 ס״מ, גובה 80 ס״מ', '80 cm wide, 80 cm high', 3000)]),
 '45': dict(he='קבר רחל', en='Rachel’s Tomb', est=True, sizes=[('רוחב 70 ס״מ, גובה 1 מטר', '70 cm wide, 1 m high', 3000)]),
 '46': dict(he='מפת הספירות', en='Map of the Sefirot', est=True, sizes=[('רוחב 1.20 מטר, גובה 80 ס״מ', '1.20 m wide, 80 cm high', 4000)]),
 '47': dict(he='באר מרים', en='Miriam’s Well', est=True, sizes=[('רוחב 1.50 מטר, גובה 1 מטר', '1.50 m wide, 1 m high', 4000)]),
 '48': dict(he='ניצוצות', en='Sparks', est=True, sizes=[('רוחב 60 ס״מ, גובה 90 ס״מ', '60 cm wide, 90 cm high', 3000)]),
 '49': dict(he='הכנר על שפת הים', en='The Fiddler by the Sea', est=True, sizes=[('רוחב 50 ס״מ, גובה 35 ס״מ', '50 cm wide, 35 cm high', 1000)]),
 '50': dict(he='שניים על הגל', en='Two on the Wave', est=True, sizes=[('רוחב 50 ס״מ, גובה 35 ס״מ', '50 cm wide, 35 cm high', 1000)]),
 '51': dict(he='שישה חסידים', en='Six Hasidim', est=True, sizes=[('רוחב 80 ס״מ, גובה 50 ס״מ', '80 cm wide, 50 cm high', 2000)]),
 '52': dict(he='בין הים למדבר', en='Between Sea and Desert', est=True, sizes=[('רוחב 35 ס״מ, גובה 50 ס״מ', '35 cm wide, 50 cm high', 1000)]),
 '53': dict(he='אמ״ש: אוויר, מים, אש', en='Air, Water, Fire', est=True, sizes=[('רוחב 50 ס״מ, גובה 70 ס״מ', '50 cm wide, 70 cm high', 1500)]),
 '54': dict(he='תפילה מול הצינורות', en='Prayer Before the Pipes', est=True, sizes=[('רוחב 50 ס״מ, גובה 50 ס״מ', '50 cm wide, 50 cm high', 2000)]),
 '55': dict(he='מדרגות הנשמות', en='Stairs of the Souls', est=True, sizes=[('רוחב 75 ס״מ, גובה 1 מטר', '75 cm wide, 1 m high', 3000)]),
 '56': dict(he='הרי המדבר', en='Desert Mountains', est=True, sizes=[('רוחב 80 ס״מ, גובה 50 ס״מ', '80 cm wide, 50 cm high', 2000)]),
 '57': dict(he='הוואדי', en='The Wadi', est=True, sizes=[('רוחב 35 ס״מ, גובה 50 ס״מ', '35 cm wide, 50 cm high', 1000)]),
 '58': dict(he='מגדל הארמונות', en='Tower of Palaces', est=True, sizes=[('רוחב 50 ס״מ, גובה 1.60 מטר', '50 cm wide, 1.60 m high', 4000)]),
 '59': dict(he='מגדל התפילין', en='The Tefillin Tower', est=True, sizes=[('רוחב 50 ס״מ, גובה 70 ס״מ', '50 cm wide, 70 cm high', 1500)]),
 '60': dict(he='תפילין של ברזל', en='Iron Tefillin', est=True, sizes=[('רוחב 80 ס״מ, גובה 80 ס״מ', '80 cm wide, 80 cm high', 3000)]),
 '61': dict(he='תפילה באש', en='Prayer in Fire', est=True, sizes=[('רוחב 50 ס״מ, גובה 50 ס״מ', '50 cm wide, 50 cm high', 2000)]),
 '62': dict(he='העיר העתיקה', en='The Old City', est=True, sizes=[('רוחב 70 ס״מ, גובה 50 ס״מ', '70 cm wide, 50 cm high', 1500)]),
 '63': dict(he='כ״ב אותיות', en='The Twenty-Two Letters', est=True, sizes=[('רוחב 60 ס״מ, גובה 80 ס״מ', '60 cm wide, 80 cm high', 3000)]),
 '65': dict(he='רחוב הספירות', en='Street of the Sefirot', est=True, sizes=[('רוחב 1 מטר, גובה 1 מטר', '1 m wide, 1 m high', 4000)]),
 '66': dict(he='היכל העמודים', en='Hall of Pillars', est=True, sizes=[('רוחב 1 מטר, גובה 90 ס״מ', '1 m wide, 90 cm high', 4000)]),
 '67': dict(he='אור על ההרים', en='Light on the Mountains', est=True, sizes=[('רוחב 80 ס״מ, גובה 50 ס״מ', '80 cm wide, 50 cm high', 2000)]),
 '68': dict(he='מגדל האור', en='Tower of Light', est=True, sizes=[('רוחב 50 ס״מ, גובה 70 ס״מ', '50 cm wide, 70 cm high', 1500)]),
}
MEDIUM = {'he': 'אקריליק על קנבס', 'en': 'Acrylic on canvas'}   # shown under every painting except NO_MEDIUM
NO_MEDIUM = {'37', '38', '49', '50', '52', '53', '56', '57', '62', '67', '68'}   # sand, straw, board or drawing: ask Avraham what to write
BOOKS = [
    dict(id='tzinorot', price=200, img=('book-esther.webp', 815, 1490),
         more=[('book-esther-1.webp', 933, 1400, 'הפתיחה: ויהי בימי אחשורוש, מעל ארמון של צינורות', 'The opening page, above a palace of pipes'),
               ('book-esther-2.webp', 790, 978, 'עמוד עם פסוקי המגילה ושני ציורי ארמונות', 'A page of verses with two palace paintings'),
               ('book-esther-3.webp', 1077, 1400, 'כפולת עמודים עם כתב המגילה וציורים בתחתית', 'A spread of the scroll text with paintings below'),
               ('book-esther-4.webp', 1240, 1230, 'כפולת ציורים על עמודים מלאים', 'A spread of full-page paintings')],
         he=('מגילת הצינורות', 'ספר מגילת אסתר עם ציורים של אברהם גיא', ''),
         en=('The Scroll of Pipes', 'The Book of Esther with paintings by Avraham Guy (Megillat HaTzinorot)', '')),
    dict(id='bereshit', price=200, img=('book-bereshit.webp', 1153, 1500),
         more=[('book-bereshit-1.webp', 1017, 1400, 'בני ציה יושבים ליד אגם, בין עצים מפותלים', 'People of Tziah by a lake, among twisted trees'),
               ('book-bereshit-2.webp', 1000, 1400, 'חומות וכיפות של ירושלים, ודמות קטנה מאירה למרגלותיהן', 'The walls and domes of Jerusalem, with a small glowing figure below'),
               ('book-bereshit-3.webp', 1006, 1400, 'עמוד קומיקס: שלמה המלך ובניהו בן יהוידע', 'A comic page: King Solomon and Benayahu ben Yehoyada'),
               ('book-bereshit-4.webp', 983, 1400, 'עמוד קומיקס: רבי יוסי, דמות שראשה נורה מאירה', 'A comic page: Rabbi Yosi, a figure with a light bulb for a head'),
               ('book-bereshit-5.webp', 1062, 1400, 'שלוש דמויות שראשיהן אור, על מדרגות אדמה', 'Three figures with heads of light, on steps of earth'),
               ('book-bereshit-6.webp', 855, 1400, 'סיפור קין, שגורש מאדמה אל ארץ', 'The story of Cain, banished from Adamah to Eretz'),
               ('book-bereshit-7.webp', 1005, 1400, 'דמויות סביב מדורה, אחת מהן מנגנת', 'Figures around a bonfire, one of them playing music'),
               ('book-bereshit-8.webp', 1026, 1400, 'תושבי ארקא, צאצאי קין, בעלי שני ראשים', 'The people of Arka, two-headed descendants of Cain')],
         he=('מעשה בראשית', 'נובלה גרפית של אברהם גיא: חמישה סיפורים מספר הזוהר', 'יצא לאור בשנת 2006, ללא שום שימוש בבינה מלאכותית'),
         en=('Ma’aseh Bereshit', 'The Work of Creation: a graphic novella by Avraham Guy, with five stories from the Zohar', 'First published in 2006, with no use of AI'),
         desc=dict(he='סיפור על גירוש אדם הראשון מגן עדן ועל המציאות של שבע הארצות, בהמון טכניקות של יצירה, ובהן אקריליק וקולאז׳.</p><p class="desc">מארצות הנמוכות יותר מגיהנם ועד הרקיע השביעי. טביעתו של חכם קדמון באוקיינוס, מפגשים מן הסוג השלישי שערכו חכמי המשנה, הגות פילוסופית על אחדות היקום, ניסויים מדעיים של שלמה המלך ויחסיו עם שדים: כל אלה מצטרפים לאפוס רחב יריעה השולח אותנו לעולמות ותודעות רחוקים, כפי שהם מתוארים בספרות הקבלית. הספר נכתב בשפת הקומיקס והנובלה הגראפית העכשווים, ומשלב טכניקות רבות ומגוונות כגון ציור, פיסול, קולאז׳ וגרפיקת מחשב.',
                   en='A story of Adam’s expulsion from the Garden of Eden and the reality of the seven lands, made with many techniques, acrylics and collage among them.</p><p class="desc">From lands lower than Gehinnom up to the seventh heaven. An ancient sage drowning in the ocean, close encounters of the third kind held by the sages of the Mishnah, philosophical thought on the unity of the universe, King Solomon’s scientific experiments and his dealings with demons: all join in a sweeping epic that sends us to distant worlds and states of mind, as described in Kabbalistic literature. Told in the language of contemporary comics and the graphic novella, it combines painting, sculpture, collage and computer graphics.')),
    dict(id='yetzurim', price=100, img=('book-yetzurim.webp', 1076, 1500),
         more=[('book-yetzurim-1.webp', 1026, 1400, 'מפה מצוירת של שבע הארצות: תבל, ציה, נשיה, גיא, ארקא, אדמה וארץ', 'An illustrated map of the seven lands: Tevel, Tziah, Neshiyah, Gei, Arka, Adamah and Eretz'),
               ('book-yetzurim-2.webp', 972, 1400, 'הפיל האדמתי, מארץ אדמה', 'The Adamah elephant, from the land of Adamah'),
               ('book-yetzurim-3.webp', 987, 1400, 'זבוב המים, מארץ ארקא', 'The water fly, from the land of Arka'),
               ('book-yetzurim-4.webp', 976, 1400, 'עצטלמוג, ממדבריות ארץ ציה', 'The Atztalmug, from the deserts of Tziah')],
         he=('יצורי שבע ארצות', 'ספר המשך ל״מעשה בראשית״: מבט על היצורים של שבע הארצות', 'כתב וצייר: אברהם גיא'),
         en=('Creatures of the Seven Lands', 'The sequel to Ma’aseh Bereshit: a look at the creatures of the seven lands', 'Written and drawn by Avraham Guy'),
         desc=dict(he='״חוזר גיא אל הארצות המסתוריות והמקסימות האלו וחושף לפני הקורא פרטים חדשים ומדהימים עליהם שהם פרי דמיונו היצירתי והופך אותן לחיות ולמרשימות לא פחות מהעולם שבו חי הקורא. הוא מתאר את החיות המאכלסות את העולמות האלו חיות כמו ׳המרבראש׳, ׳הפרפר הארקאי׳, ׳חתולי גיא׳, ׳שבלולי נשיה׳, ׳הפיל האדמתי׳, ׳יצורי ארץ ציה׳, ורבים אחרים מוזרים ומקסימים.</p><p class="desc">אברהם גיא אינו רק ׳צייר׳, הוא נוסע לעולמות רחוקים ובספר זה יוצר גיא מעין אנציקלופדיה – לקסיקון – ספר מסע בעולמות האחרים המתוארים במקורותינו שהיא בגדר יחידה במינה בספרות הישראלית העכשווית ומשאירה את הקורא מוקסם ונרגש.״</p><p class="desc"><b>אלי אשד, מתוך גב הספר</b>',
                   en='“Guy returns to these mysterious, enchanting lands and reveals new and astonishing details about them, the fruit of his creative imagination, making them as alive and impressive as the reader’s own world. He describes the animals that inhabit these worlds, such as the ‘Marbarosh’, the ‘Arka butterfly’, the ‘cats of Gei’, the ‘snails of Neshiyah’, the ‘Adamah elephant’, the ‘creatures of Tziah’ and many others, strange and charming.</p><p class="desc">Avraham Guy is not only a ‘painter’. He is a traveler to distant worlds, and in this book he creates a kind of encyclopedia, a lexicon, a travel book of the other worlds described in our sources, one of a kind in contemporary Israeli literature, that leaves the reader enchanted and moved.”</p><p class="desc"><b>Eli Eshed, from the back cover (translated)</b>')),
    dict(id='metzoraim', price=150, img=('book-metzoraim.webp', 1057, 1500),
         more=[('book-metzoraim-1.webp', 900, 1290, 'פתיחת הסיפור: רבי יצחק היה הולך לגינת ביתן של אביו', 'The story opens: Rabbi Yitzchak was walking to his father’s estate'),
               ('book-metzoraim-2.webp', 900, 1290, 'רבי יצחק רואה אדם שסר לצד הדרך לנוח', 'Rabbi Yitzchak sees a man who has turned aside to rest'),
               ('book-metzoraim-3.webp', 946, 1400, 'דמויות בגלימות נשענות על מקלות, וכתב יד אדום', 'Robed figures leaning on staffs, with red handwriting'),
               ('book-metzoraim-4.webp', 957, 1400, 'דמויות בברדסים, סימנים אדומים וכתב יד', 'Hooded figures, red signs and handwriting'),
               ('book-metzoraim-5.webp', 969, 1400, 'גרגרת, שד מארץ גיא', 'Gargeret, a demon from the land of Gei'),
               ('book-metzoraim-6.webp', 946, 1400, 'צללית של יצור מתחת לכתב יד אדום', 'The shadow of a creature below red handwriting'),
               ('book-metzoraim-7.webp', 992, 1400, 'גב הספר', 'The back cover')],
         he=('מעשה המצורעים', 'מעשה המצורעים מעיר סרוניא: נובלה גרפית, מעשה מופלא מספר הזוהר', ''),
         en=('The Tale of the Lepers', 'The lepers from the city of Sarunia: a graphic novella, a wondrous tale from the Zohar (Ma’aseh HaMetzoraim)', ''),
         desc=dict(he='״רבי יצחק היה הולך לגינת ביתן של אביו. ראה אדם אחד שסר לצד הדרך לנוח מעט במשא הקשור על כתפיו.״ כך נפתח הסיפור, על פי זוהר תזריע, דף נ״א.</p><p class="desc">הספר הוא חלק מסדרת חוברות קומיקס ״לכל מה שהוא מוזר מפחיד מעל הטבע המתוארים במקורותינו״.',
                   en='“Rabbi Yitzchak was walking to his father’s estate. He saw a man who had turned aside from the road to rest a little with the load tied to his shoulders.” So the story opens, following Zohar Tazria, page 51.</p><p class="desc">The book is part of a comic book series for everything strange, frightening and supernatural described in our sources.')),
    dict(id='talsam', price=150, img=('book-talsam.webp', 1057, 1500),
         more=[('book-talsam-1.webp', 968, 1400, 'עמוד השער: טאלסאם, ספר החזיונות', 'The title page: Talsam, the Book of Visions'),
               ('book-talsam-2.webp', 910, 1350, 'פתיחת החלום: חלמתי חלום גדול ושכחתיו', 'The dream begins: “I dreamed a great dream and forgot it”'),
               ('book-talsam-3.webp', 910, 1350, 'רבי חיים ויטל, עיניו עצומות', 'Rabbi Chaim Vital, his eyes closed'),
               ('book-talsam-4.webp', 930, 1350, 'רבי חיים ויטל ובנו שמואל יושבים על שפת הים', 'Rabbi Chaim Vital and his son Shmuel sitting by the sea'),
               ('book-talsam-5.webp', 930, 1350, 'ההר הגבוה וכותל האבנים על שפת הים', 'The high mountain and the stone wall by the sea'),
               ('book-talsam-6.webp', 920, 1400, 'הקרב עם המפלצת', 'The battle with the monster'),
               ('book-talsam-7.webp', 920, 1400, 'המפלצות באות לעזור זו לזו', 'The monsters come to help one another'),
               ('book-talsam-8.webp', 992, 1400, 'גב הספר', 'The back cover')],
         he=('טאלסאם', 'נובלה גרפית של אברהם גיא, מבוססת על אחד החזיונות שראה רבי חיים ויטל זצ״ל בספרו ״ספר החזיונות״', ''),
         en=('Talsam', 'A graphic novella by Avraham Guy, based on one of the visions Rabbi Chaim Vital recorded in his Book of Visions (Sefer HaChezyonot)', ''),
         desc=dict(he='חלום בלהות שחלם רבי חיים ויטל על אבן אחת שנהפכה למפלצת מצמררת שבאה להילחם איתו...</p><p class="desc">חלום זה משקף את מלחמות הס״מ וגונדא (פמליה) דיליה (שלו) יחד עם כוח הקדושה, שכל אחד מנסה להכניע את שכנגדו, וכמה חלומות מסוג זה מצויים בספר ״החזיונות״ של רבי חיים ויטל זצ״ל.</p><p class="desc">חזיון הטאלסאם נמצא בספר החזיונות, דף קס״ז, אות מ״ד.',
                   en='A nightmare dreamed by Rabbi Chaim Vital, about a stone that turned into a chilling monster and came to fight him...</p><p class="desc">The dream reflects the wars of Samael and his host with the power of holiness, each trying to subdue the other. Several dreams of this kind appear in Rabbi Chaim Vital’s Book of Visions.</p><p class="desc">The vision of the Talsam is found in the Book of Visions, page 167, section 44.')),
    dict(id='arka', price=150, img=('book-arka.webp', 1056, 1500),
         more=[('book-arka-1.webp', 953, 1400, 'האיש מתעורר בארץ ארקא, מוקף בדמויות שקוראות לו אבא', 'The man wakes in the land of Arka, surrounded by figures who call him father'),
               ('book-arka-2.webp', 944, 1400, 'האיש נמלט אל ההר', 'The man flees to the mountain'),
               ('book-arka-3.webp', 908, 1400, 'עמוד קומיקס: הגעת לארץ ארקא', 'A comic page: “You have reached the land of Arka”'),
               ('book-arka-4.webp', 1150, 1100, 'עמוד מתוך החוברת', 'A page from the book'),
               ('book-arka-5.webp', 981, 1400, 'גב החוברת', 'The back cover')],
         he=('הנפילה לארץ ארקא', 'מעשיות משבע ארצות: חוברת קומיקס של אברהם גיא', '2022'),
         en=('The Fall to the Land of Arka', 'Tales from the Seven Lands: a comic book by Avraham Guy', '2022'),
         desc=dict(he='מעשה באדם שנפל לארץ ארקא ועובר שם הרפתקה.</p><p class="desc"><b>ספר בהמשכים, חלק ראשון.</b> חכו לחלק השני, עובדים עליו עכשיו.',
                   en='The story of a man who fell to the land of Arka, and the adventure he goes through there.</p><p class="desc"><b>A continuing story, part one.</b> Part two is in the works.')),
    dict(id='raba', price=100, img=('book-raba.webp', 1048, 1500),
         more=[('book-raba-1.webp', 912, 1400, 'רבה בר בר חנה רואה צפרדע גדולה כמו כרך של שישים בתים', 'Rabbah bar bar Hana sees a frog as big as a town of sixty houses'),
               ('book-raba-2.webp', 965, 1400, 'הצפרדע הענקית בתוך העיר', 'The giant frog in the city'),
               ('book-raba-3.webp', 941, 1400, 'התנין והצפרדע', 'The crocodile and the frog'),
               ('book-raba-4.webp', 884, 1400, 'בא תנין ובלע לאותו צפרדע', 'A crocodile came and swallowed the frog'),
               ('book-raba-5.webp', 951, 1400, 'אסטרונאוט עם ציצית בחלל, ודברי רב פפא בר שמואל', 'An astronaut wearing tzitzit in space, with the words of Rav Pappa bar Shmuel'),
               ('book-raba-6.webp', 996, 1400, 'גב הספר', 'The back cover')],
         he=('מעשה מרבה בר בר חנה', 'אגדות חז״ל בקומיקס של אברהם גיא', ''),
         en=('The Tale of Rabbah bar bar Hana', 'Legends of the Sages in a comic book by Avraham Guy', ''),
         desc=dict(he='אגדות מופלאות משנים קדמוניות.</p><p class="desc">״שלא כשאר האגדות הרבות הקדמוניות שונים הם אגדות של רבה בר בר חנה במוזרותם, ועל כן הציתו את סקרנותם של רבים וגם מבין אומות העולם.״</p><p class="desc"><b>מתוך גב הספר</b>',
                   en='Wondrous legends from ancient times.</p><p class="desc">“Unlike the many other ancient legends, those of Rabbah bar bar Hana stand apart in their strangeness, and so they have sparked the curiosity of many, among the nations of the world as well.”</p><p class="desc"><b>From the back cover (translated)</b>')),
    dict(id='rashbi', price=150, img=('book-rashbi.webp', 1182, 1500),
         more=[('book-rashbi-1.webp', 880, 1130, 'פתיחת הסיפור: גדולי ישראל יושבים ודנים בימי השלטון הרומי', 'The story opens: the sages in discussion under Roman rule'),
               ('book-rashbi-2.webp', 900, 1130, 'רשב״י מעז לומר את דעתו על הרומאים', 'Rashbi dares to speak his mind about the Romans'),
               ('book-rashbi-3.webp', 1108, 1400, 'רשב״י מזדעזע: איך עוזבים את התורה הנצחית?', 'Rashbi is shaken: how can they leave the eternal Torah?'),
               ('book-rashbi-4.webp', 1088, 1400, 'רשב״י מדבר אל המלאך', 'Rashbi speaks to the angel'),
               ('book-rashbi-5.webp', 930, 1230, 'אליהו הנביא יורד אל פתח המערה', 'Elijah the Prophet comes down to the mouth of the cave'),
               ('book-rashbi-6.webp', 930, 1220, 'רבי פנחס יוצא לחפש את רשב״י וחוצה את הכינרת', 'Rabbi Pinchas sets out to find Rashbi and crosses the Kinneret'),
               ('book-rashbi-7.webp', 930, 1180, 'לימוד בספר, עם דברי הזוהר על אילן החיים', 'Studying a book, with words of the Zohar on the Tree of Life'),
               ('book-rashbi-8.webp', 1127, 1400, 'גב הספר', 'The back cover')],
         he=('מעשה מרבי שמעון במערה', 'נובלה גרפית של אברהם גיא על רבי שמעון בר יוחאי', ''),
         en=('The Tale of Rabbi Shimon in the Cave', 'A graphic novella by Avraham Guy about Rabbi Shimon bar Yochai', ''),
         desc=dict(he='סיפורו של רבי שמעון בר יוחאי במערה, שמורכב מכמה סיפורים יחד, מספר הזוהר ומהתלמוד.</p><p class="desc">״נובלה גראפית על ימיו של התנא רבי שמעון בר יוחאי זיע״א במערה, במחבואו מהשלטונות הרומיים. הסיפור התלמודי מסתעף לכיוונים בלתי צפויים, ומתוך העלילה אנו מציצים אל מחוזות המיסתורין של היהדות, בערש היוולדו של ספר הזוהר.״</p><p class="desc"><b>מתוך גב הספר</b>',
                   en='The story of Rabbi Shimon bar Yochai in the cave, woven from several stories in the Zohar and the Talmud.</p><p class="desc">“A graphic novella about the days of the sage Rabbi Shimon bar Yochai in the cave, in hiding from the Roman authorities. The Talmudic story branches in unexpected directions, and through the plot we glimpse the mystical realms of Judaism, at the cradle of the Zohar.”</p><p class="desc"><b>From the back cover (translated)</b>')),
    dict(id='mazik', price=100, img=('book-mazik.webp', 1057, 1500),
         more=[('book-mazik-1.webp', 980, 1000, 'עמוד השער: מעשה המזיק ששכן בבית מדרשו של אביי', 'The title page'),
               ('book-mazik-2.webp', 950, 1360, 'דמות עם ספר בבית המדרש, וקטע משער שבירת הכלים', 'A figure with a book in the study hall, with a passage from the Gate of the Breaking of the Vessels'),
               ('book-mazik-3.webp', 900, 1280, 'פתיחת הסיפור: נס שקרה לרב אחא בר יעקב', 'The story opens: a miracle that happened to Rav Acha bar Yaakov'),
               ('book-mazik-4.webp', 910, 1290, 'דמות בגלימה הולכת ברחוב העיר', 'A cloaked figure walking down a city street'),
               ('book-mazik-5.webp', 987, 1400, 'המזיק בעל שבע הגולגולות', 'The demon with seven skulls'),
               ('book-mazik-6.webp', 983, 1400, 'רב אחא מתפלל, וראשי המזיק נופלים', 'Rav Acha prays, and the demon’s heads fall')],
         he=('מעשה המזיק ששכן בבית מדרשו של אביי', 'חוברת מצוירת על פי מסכת קידושין, דף כ״ט ע״ב', 'כתב וצייר: אברהם גיא · 2024'),
         en=('The Demon in Abaye’s Study Hall', 'An illustrated book based on the Talmud, tractate Kiddushin 29b', 'Written and drawn by Avraham Guy · 2024'),
         desc=dict(he='סיפור תלמודי על מלחמתו של אחד החכמים עם שד בעל שבעה ראשים.</p><p class="desc">״מסופר על נס שקרה לו לרב אחא בר יעקב כששלח את בנו רב יעקב ללמוד אצל חכם אביי. לאחר שהבן לא סיפק את רצון אביו הלך רב אחא ללמוד במקומו.״</p><p class="desc"><b>מתוך פתיחת הסיפור</b>',
                   en='A Talmudic story of one sage’s battle with a seven-headed demon.</p><p class="desc">“It is told of a miracle that happened to Rav Acha bar Yaakov when he sent his son, Rav Yaakov, to study with the sage Abaye. When the son did not satisfy his father, Rav Acha went to study in his place.”</p><p class="desc"><b>From the opening of the story (translated)</b>')),
    dict(id='tzelem', price=200, last=True, img=('book-tzelem.webp', 1039, 1500),
         more=[('book-tzelem-1.webp', 960, 1400, 'עמוד השער: ספר הצלם', 'The title page: The Book of the Tzelem'),
               ('book-tzelem-2.webp', 933, 1400, 'אנשים מרובעים ואופניים עם גלגלים מרובעים', 'Square people, and bicycles with square wheels'),
               ('book-tzelem-3.webp', 949, 1400, 'דמות מרובעת, ובבועה: היא צהובה ועגולה', 'A square figure, and a speech bubble: “It is yellow and round”'),
               ('book-tzelem-4.webp', 936, 1400, 'רוכב אופנוע עם גלגלים מרובעים בעיר', 'A motorcyclist on square wheels in the city'),
               ('book-tzelem-5.webp', 930, 1370, 'ילדים ברחוב, וילד בפתח כיתה א׳', 'Children in the street, and a child at the door of first grade'),
               ('book-tzelem-6.webp', 948, 1400, 'דמות יושבת וקוראת', 'A figure sitting and reading'),
               ('book-tzelem-7.webp', 933, 1400, 'דמות רכונה בחדר אפל', 'A figure bent over in a dark room'),
               ('book-tzelem-8.webp', 927, 1400, 'קשת של קווים ישרים בשחור־לבן', 'A rainbow of straight lines in black and white')],
         he=('הצֶּלֶם', 'נובלה גרפית יהודית של אברהם גיא, כמעט ללא מילים', ''),
         en=('HaTzelem', 'The Image: a Jewish graphic novella by Avraham Guy, almost without words', ''),
         desc=dict(he='עולם מרובע בשחור־לבן, שבו אנשים מרובעים חיים לפי דת הנימוסים. דור אחרי דור הם מגדלים את ילדיהם על אותה טעות, שאין במציאות דבר מחוץ למרובע, עד שכולם משועבדים להיגיון של השכל האנושי.',
                   en='A square world in black and white, where square people live by the religion of manners. Generation after generation they raise their children on the same mistake, that nothing exists outside the square, until everyone is enslaved to the logic of the human mind.')),
    dict(id='tzelem-special', price=300, tag=dict(he='מהדורה מיוחדת', en='Special edition'), img=('book-tzelem-special.webp', 1025, 1500),
         more=[('book-tzelem-special-1.webp', 936, 1400, 'עמוד השער: הצלם, נובלה גראפית מאת אברהם גיא', 'The title page'),
               ('book-tzelem-special-2.webp', 912, 1400, 'תרנגול וחיה בעלת גוף מרובע', 'A rooster and an animal, built of flat planes'),
               ('book-tzelem-special-3.webp', 913, 1400, 'מגן דוד בשכבות צבע', 'A Star of David in layers of paint'),
               ('book-tzelem-special-4.webp', 919, 1400, 'עמוד טקסט: האריז״ל על עיגולים ויושר', 'A text page: the Arizal on circles and straightness')],
         he=('הצֶּלֶם, מהדורה מיוחדת', 'נובלה גרפית של אברהם גיא, עם ג׳קט בחיתוך לייזר ודפים ייחודיים', 'הוצאת אמנות לעם, 2005'),
         en=('HaTzelem, special edition', 'A graphic novella by Avraham Guy, with a laser-cut jacket and unique pages', 'Omanut La’am, 2005'),
         desc=dict(he='המהדורה המיוחדת של הנובלה הגרפית על העולם המרובע: ג׳קט עם חיתוך לייזר, ובפנים דפים ייחודיים שאינם במהדורה הרגילה.',
                   en='The special edition of the graphic novella about a square world: a laser-cut jacket, and unique pages inside that are not in the regular edition.')),
    dict(id='haggadah', price=100, img=('book-haggadah.webp', 1108, 1500),
         more=[('book-haggadah-1.webp', 982, 1400, 'קדש, סדר כוונת כוס א׳', 'Kadesh, with the intentions for the first cup'),
               ('book-haggadah-2.webp', 953, 1400, 'מגיד: הא לחמא עניא', 'Maggid: Ha Lachma Anya'),
               ('book-haggadah-3.webp', 900, 1360, 'עבדים היינו לפרעה במצרים', 'Avadim Hayinu: We were slaves to Pharaoh in Egypt'),
               ('book-haggadah-4.webp', 930, 1370, 'אנו ובנינו ובני בנינו', 'The continuation of Avadim Hayinu'),
               ('book-haggadah-5.webp', 931, 1400, 'ארבעת הבנים, כנגד ארבע הכוסות וארבעת העולמות', 'The Four Sons, set against the four cups and the four worlds'),
               ('book-haggadah-6.webp', 880, 1330, 'ברוך שומר הבטחתו לישראל', 'Baruch Shomer Havtachato'),
               ('book-haggadah-7.webp', 920, 1390, 'והיא שעמדה לאבותינו ולנו', 'Vehi She’amda')],
         he=('הגדה של פסח', 'מצוירת כולה בעיפרון על ידי אברהם גיא, עם פרשנות קבלית', ''),
         en=('Passover Haggadah', 'Drawn entirely in pencil by Avraham Guy, with Kabbalistic commentary', ''),
         desc=dict(he='הפרשנות מפי המקובל רבי יעקב קאפיל ליפשיץ ז״ל ממעזיריטש, מחבר הספר ״שערי גן עדן״.',
                   en='The commentary is by the Kabbalist Rabbi Yaakov Koppel Lifshitz of Mezeritch, author of Sha’arei Gan Eden (The Gates of the Garden of Eden).')),
]
TXT = {
 'he': dict(out='index.html', other='en.html', title='אברהם גיא אומנות | ספרים וציורים', h='אברהם גיא אומנות', kind='נובלות גרפיות',
    desc='האתר של הצייר אברהם גיא: ציורים למכירה, נובלות גרפיות וקומיקס יהודי בהשראת הזוהר, התלמוד והקבלה. כל הציורים, הספרים והמחירים.',
    buy='להזמנת הספר', last='עותקים אחרונים', ask='המחיר יתווסף בקרוב', photo='תמונת הספר תתווסף כאן', inside='הצצה פנימה', about='על אברהם גיא', bio='עושר הביטוי של האמנות הפלסטית והקולנוע הן תבנית נוף מולדתו של אברהם גיא, בסביבת אמנים ביפו בה גדל ובלימודיו בבית ספר אבני. בגיל 22 פילס את דרכו אל היהדות וגילה עולם הפוך. עולם מילולי, מצומצם בויזואליות ועשיר בתכניו המופשטים. לדבריו, תיקון העולם על פי הקבלה הוא חיבור העליונים עם התחתונים. בשנים האחרונות הוא רואה אתגר לבטא את פנימיות התכנים אותם הוא לומד בכלים החיצוניים אותם ספג מינקותו. מרחב הפעולה של אברהם גיא הוא עולם הקומיקס האוונגארדי, המדע הבדיוני והנובלה הגראפית האפילה של שני העשורים האחרונים – אל תוכו הוא יוצק תוכן מפתיע.', zoom='הגדלה', close='סגירה', how='איך מזמינים?', back='לכל הספרים', prev='הספר הקודם', next='הספר הבא', all='כל הספרים', steps='לוחצים על כפתור ההזמנה ליד הספר או הציור ונפתחת הודעת וואטסאפ מוכנה עם השם שלו. שולחים, וחוזרים אליכם לתאם תשלום ומשלוח.', cover='כריכת הספר'),
 'en': dict(out='en.html', other='index.html', title='Avraham Guy Art | Books and paintings', h='Avraham Guy Art', kind='Graphic novellas',
    desc='Artist Avraham Guy: paintings for sale, graphic novellas and Jewish comics inspired by the Zohar, the Talmud and Kabbalah. All the paintings, books and prices.',
    buy='Order this book', last='Last copies', ask='Price coming soon', photo='Book photo goes here', inside='A look inside', about='About Avraham Guy', bio='The rich expression of visual art and cinema is Avraham Guy’s native landscape, from the artists’ surroundings in Jaffa where he grew up to his studies at the Avni school. At 22 he made his way to Judaism and discovered an opposite world: verbal, sparse in images and rich in abstract ideas. In his words, repairing the world according to Kabbalah means joining the upper with the lower. In recent years he has taken on the challenge of expressing the inner meaning of what he studies with the outward tools he absorbed since infancy. He works in the world of avant-garde comics, science fiction and the dark graphic novella of the last two decades, and pours surprising content into it.', zoom='Enlarge', close='Close', how='How do I order?', back='All books', prev='Previous book', next='Next book', all='All books', steps='Tap the order button by a book or a painting and a WhatsApp message opens with its name already in it. Send it, and we’ll get back to you to arrange payment and shipping.', cover='Cover of'),
}
MORE = {
 'he': dict(nav=(('shop','ספרים'),('art','ציורים'),('author','על אברהם גיא'),('order','איך מזמינים')), skip='דילוג לתוכן', books='הספרים', w1='ספרים וציורים', d1='ספרים', d2='ציורים', n1='{} ספרים, מ־₪{:,}', n2='{} ציורים, מ־₪{:,}', g1='לכל הספרים', g2='לכל הציורים', zp='התמונה הקודמת', znx='התמונה הבאה', art='הציורים', artp='הציורים של אברהם גיא שואבים השראה מהזוהר, מהגמרא ומהקבלה.', allart='עוד ציורים', pno='ציור', by1='אברהם גיא', soon='המחיר יתווסף בקרוב', order='להזמנת הציור', askp='שאלו על הציור', say='ההזמנה בהודעה באינסטגרם. כתבו בה את שם הציור.', cm='ס״מ', near='צפייה מקרוב', zin='להתקרב', zout='להתרחק', back='חזרה', og='נובלות גרפיות וציורים בהשראת הזוהר, התלמוד והקבלה. בוחרים ומזמינים בוואטסאפ.', wab='שלום אברהם, אשמח להזמין את הציור ״{}״ ({}). ראיתי אותו באתר.', cardw=('שלום אברהם, אשמח להזמין את החוברת ״תלמוד שבע הארצות״. ראיתי אותה באתר.', 'שלום אברהם, אשמח להזמין חולצה או כיפה בהזמנה אישית. ראיתי באתר.'), bwab='שלום אברהם, אשמח להזמין את הספר ״{}״ ({}). ראיתי אותו באתר.', bwaq='שלום אברהם, אשמח לפרטים על הספר ״{}״. ראיתי אותו באתר.', waq='שלום אברהם, אשמח לפרטים על הציור ״{}״. ראיתי אותו באתר.', sayw='נפתחת הודעת וואטסאפ מוכנה עם שם הציור. נשאר רק לשלוח.', est='הגודל והמחיר משוערים ויאושרו סופית בהודעה.', fp='מחיר', fs='גודל', fo='סדר', any='הכול', p1='עד ₪2,000', p3='מעל ₪3,000', s1='עד 60 ס״מ', s2='61–100 ס״מ', s3='מעל 1 מטר', o0='מומלצים', o1='מהזול ליקר', o2='מהיקר לזול', count='# ציורים', none='אין כרגע ציורים כאלה. נסו מחיר או גודל אחר.', rm='איך זה נראה על הקיר', work='יצירה של אברהם גיא, מספר',
   cards=(('sun','ציורים למכירה','התאהבתם בציור? כתבו לנו איזה, ונחזור אליכם עם הפרטים.','לפרטים על ציור'),('blue','תלמוד שבע הארצות','חוברת בת 44 עמודים. מסע מהמקורות ועד המפגש האישי שלכם, על פי הזוהר, ספר יצירה, הרמ״ק, האר״י ורבי נחמן.','אני רוצה חוברת'),('sun','חולצות וכיפות','חולצה או כיפה בהזמנה אישית. כתבו לנו מה תרצו.','להזמנה אישית')),
   ig='אינסטגרם', stmt='הצהרת נגישות', top='חזרה למעלה', again='לצפייה בפתיחה', by='האתר עוצב ונבנה על ידי', me='אביחי אהרוני', lang=('en','English'), menu='תפריט ראשי', sn='אברהם גיא אומנות'),
 'en': dict(nav=(('shop','Books'),('art','Paintings'),('author','About Avraham Guy'),('order','How to order')), skip='Skip to content', books='The books', w1='Books and paintings', d1='Books', d2='Paintings', n1='{} books, from ₪{:,}', n2='{} paintings, from ₪{:,}', g1='See all the books', g2='See all the paintings', zp='Previous image', znx='Next image', art='Paintings', artp='Avraham Guy’s paintings draw on the Zohar, the Gemara and Kabbalah.', allart='More paintings', pno='Painting', by1='Avraham Guy', soon='Price coming soon', order='Order this painting', askp='Ask about this painting', say='You order by Instagram message. Include the painting’s name.', cm='cm', near='View up close', zin='Zoom in', zout='Zoom out', back='Back', og='Graphic novellas and paintings inspired by the Zohar, the Talmud and Kabbalah. Choose one and order on WhatsApp.', wab='Hello Avraham, I’d like to order the painting “{}” ({}). I saw it on your website.', cardw=('Hello Avraham, I’d like to order the booklet “Study of the Seven Lands”. I saw it on your website.', 'Hello Avraham, I’d like to order a custom shirt or kippah. I saw it on your website.'), bwab='Hello Avraham, I’d like to order the book “{}” ({}). I saw it on your website.', bwaq='Hello Avraham, I’d like to know more about the book “{}”. I saw it on your website.', waq='Hello Avraham, I’d like to know more about the painting “{}”. I saw it on your website.', sayw='This opens a WhatsApp message with the painting’s name already in it. Just press send.', est='Size and price are estimates, to be confirmed by message.', fp='Price', fs='Size', fo='Sort by', any='All', p1='Up to ₪2,000', p3='Over ₪3,000', s1='Up to 60 cm', s2='61–100 cm', s3='Over 1 m', o0='Recommended', o1='Price: low to high', o2='Price: high to low', count='# paintings', none='No paintings like that right now. Try another price or size.', rm='See it on a wall', work='Work by Avraham Guy, number',
   cards=(('sun','Paintings for sale','Fallen for a painting? Tell us which one and we’ll get back to you with the details.','Ask about a painting'),('blue','Study of the Seven Lands','A 44-page booklet. A journey from traditional sources to your own personal encounter, drawing on the Zohar, Sefer Yetzirah, the Ramak, the Ari and Rabbi Nachman.','Get the booklet'),('sun','Shirts and kippot','A shirt or a kippah, made to order. Tell us what you’d like.','Place a custom order')),
   ig='Instagram', stmt='Accessibility statement', top='Back to top', again='Watch the opening', by='Site designed and built by', me='Avihay Aharony', lang=('he','עברית'), menu='Main menu', sn='Avraham Guy Art'),
}
CSS = """<style>
#shop{padding-top:clamp(40px,5vw,72px)}
#shop .lead{margin-top:22px;font-size:1.375rem}
#shop .top{margin:0;font:900 clamp(3rem,8.4vw,7.25rem)/1.12 Dfus,Ruhl,serif}html[lang=en] #shop .top{font-size:clamp(2.75rem,7vw,6rem)}
#shop .kind{font:900 clamp(1.875rem,4vw,3.25rem)/1.1 Dfus,Ruhl,serif;color:var(--red);margin-top:12px}
.books{display:grid;gap:clamp(80px,9vw,130px);margin:64px 0 0;padding:0;list-style:none}
.book{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:36px clamp(32px,6vw,90px);align-items:center}
.book h2{font-size:clamp(2.5rem,5vw,4.25rem)}.book .sub{font-size:1.375rem;margin-top:14px}.book .pub{margin-top:4px}
.book .desc{margin-top:18px;max-width:40em}
.last{display:inline-block;margin-top:24px;background:var(--red);color:#fff;font:1.8125rem/1 Hand,cursive;padding:8px 18px 6px;transform:rotate(-2deg)}.last+.price{margin-top:14px}
html.hc .last{background:#FFE14D;color:#000!important}html.plain .last{font-family:Heebo,Arial,sans-serif;font-size:1.25rem}
.price{font:900 3.25rem/1 Dfus,Ruhl,serif;font-variant-numeric:lining-nums;margin:26px 0 24px}.price.soon{font-size:1.75rem;color:var(--red)}
.book .pic{width:fit-content;max-width:min(100%,380px);margin-inline:auto}
.book button{display:block;border:0;padding:0;background:none;cursor:zoom-in;width:100%}
.peek{margin-top:40px}.peek ul{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:12px 0 0;padding:0;list-style:none}.peek img{aspect-ratio:3/4;object-fit:cover;box-shadow:0 4px 12px rgba(18,33,63,.25);transition:transform .2s}.peek button:hover img{transform:translateY(-4px)}
#zoom{border:0;padding:0;width:100vw;height:100dvh;max-width:none;max-height:none;background:#081022}
#zoom[open]{display:grid;grid-template:minmax(0,1fr) auto/64px minmax(0,1fr) 64px;gap:12px;padding:16px 12px;color:#fff}
#zoom img{grid-area:1/2;width:100%;height:100%;min-height:0;object-fit:contain}
#zoom button{border:2px solid #fff;border-radius:4px;background:none;color:#fff;font:700 1.125rem Heebo,Arial,sans-serif;cursor:pointer;min-height:52px}#zoom button:hover{background:#fff;color:#0D1830}
#zoom .go{width:52px;padding:0;align-self:center;justify-self:center;display:grid;place-items:center}#zoom .go svg{width:26px}[dir=ltr] #zoom .go svg{transform:scaleX(-1)}
#zprev{grid-area:1/1}#znext{grid-area:1/3}#zoom.solo .go,#zoom.solo #zn{display:none}
.zbar{grid-area:2/1/3/4;display:flex;flex-wrap:wrap;gap:10px 28px;align-items:center;justify-content:center}.zbar button{padding:0 28px}#zcap:empty{display:none}#zcap b{font:900 1.625rem/1.1 Dfus,Ruhl,serif;display:block}#zcap span{display:block}
@media(max-width:700px){#zoom[open]{grid-template:minmax(0,1fr) auto auto/1fr 1fr}#zoom img{grid-area:1/1/2/3}#zprev{grid-area:3/1}#znext{grid-area:3/2}#zoom .go{width:100%}.zbar{grid-area:2/1/3/3}}
/* הכניסה / the entrance */
#home{padding-block:clamp(22px,3vw,44px) clamp(36px,4vw,60px)}#home h1{margin:0;font:900 clamp(2.5rem,6vw,4.75rem)/1.1 Dfus,Ruhl,serif}#home .who{font:900 clamp(1.375rem,2.8vw,2.125rem)/1.2 Dfus,Ruhl,serif;margin-top:6px}
.doors{display:grid;grid-template-columns:1fr 1fr;gap:28px;margin-top:clamp(18px,2.4vw,32px)}.door{display:flex;flex-direction:column;text-decoration:none;color:var(--ink);background:#fff;box-shadow:0 8px 24px rgba(18,33,63,.2);transition:transform .2s}.door:hover{color:var(--ink);transform:translateY(-4px)}
.door .pics{display:flex;justify-content:center;gap:4%;height:clamp(170px,23vw,300px);padding:22px 5% 0}.door img{width:auto;height:auto;max-height:100%;min-width:0;object-fit:contain;box-shadow:0 1px 2px rgba(18,33,63,.35),0 10px 18px rgba(18,33,63,.3)}
.bk .pics{align-items:flex-end;background:#6CC4E0 url(img/tzfat.jpg) 50% 0/cover;border-bottom:14px solid #17457C}.bk img{max-width:27%}.pt .pics{align-items:center;background:#ECEBE6;padding-bottom:22px;border-bottom:14px solid #D9D7CF}.pt img:nth-child(1){max-width:42%}.pt img:nth-child(2){max-width:19%}.pt img:nth-child(3){max-width:28%}
.say{display:grid;grid-template-columns:1fr auto;align-items:center;gap:2px 16px;padding:18px 22px 20px}.say b{font:900 clamp(1.75rem,3vw,2.5rem)/1.1 Dfus,Ruhl,serif}.say span{grid-row:2;font-size:1.125rem}.say i{grid-area:1/2/3/3;font-style:normal}.door:hover .btn{background:var(--red)}
@media(max-width:700px){#home{padding-block:16px 32px}.doors{grid-template-columns:1fr;gap:16px;margin-top:16px}.door .pics{height:118px;padding-top:10px;border-bottom-width:8px}.pt .pics{padding-bottom:10px}.say{padding-block:10px 12px;padding-inline:14px 54px;column-gap:8px}.say span{font-size:1rem}.say .btn{padding:8px 12px;min-height:48px;font-size:1.0625rem}}
@media(prefers-reduced-motion:reduce){.door{transition:none}}
html.hc :is(.door,#zoom.shop){background:#000;color:#fff}html.hc .door{outline:2px solid #fff}html.hc #zoom.shop button{color:#fff;border-color:#fff}html.hc #zoom.shop button:hover{background:#fff;color:#000}
/* דף ציור / painting page */
#zoom.shop{background:#FBFAF7}#zoom.shop[open]{color:var(--ink);grid-template:minmax(0,1fr)/52px minmax(0,1fr) 52px minmax(250px,26vw);padding:20px 18px;gap:14px}
#zoom.shop img{padding:4px;filter:drop-shadow(0 10px 14px rgba(18,33,63,.3))}#zoom.shop button{border-color:var(--ink);color:var(--ink)}#zoom.shop button:hover{background:var(--ink);color:#fff}
#zoom.shop .zbar{grid-area:1/4/2/5;flex-direction:column;align-items:stretch;justify-content:center;gap:16px;overflow:auto}#zoom.shop #zcap b{font-size:2.25rem;margin-bottom:12px}#zoom.shop #zcap span{font-size:1.125rem}#zoom.shop #zcap .zp{font:900 2.5rem/1 Dfus,Ruhl,serif;margin:20px 0}#zoom.shop #zcap .zq{font-size:1.25rem;margin:18px 0}#zoom.shop #zcap small{display:block;font-size:1rem;margin-top:10px}#zoom.shop #zcap .btn{display:flex}#zoom.shop #zn{text-align:center}
#zr,#zroom{display:none}#zoom.shop.dim #zr{display:block}#zoom.room>img{visibility:hidden}
#zoom.room #zroom{display:block;grid-area:1/2;position:relative;overflow:hidden;background:linear-gradient(#EDEBE4 0 84%,#B99D7C 84%)}#zoom.shop #zroom img{position:absolute;padding:0;height:auto;min-height:0;filter:none;box-shadow:0 2px 3px rgba(0,0,0,.4),0 14px 22px rgba(0,0,0,.28)}#zroom svg{position:absolute}
@media(max-width:900px){#zoom.shop[open]{grid-template:minmax(0,1fr) auto auto/1fr 1fr;padding:12px 16px;gap:10px}#zoom.shop>img,#zoom.room #zroom{grid-area:1/1/2/3}#zoom.shop .zbar{grid-area:2/1/3/3;gap:8px;max-height:56dvh}#zoom.shop #zcap b{font-size:1.625rem;margin-bottom:4px}#zoom.shop #zcap .zp{font-size:1.75rem;margin:8px 0}#zoom.shop #zcap .zq{margin:8px 0}#zoom.shop #zprev{grid-area:3/1}#zoom.shop #znext{grid-area:3/2}}
@media(max-width:900px){#zoom.shop[open]{padding-top:60px}#zoom.shop #zx{position:fixed;top:8px;inset-inline-end:14px;min-height:44px;padding:0 18px;background:#FBFAF7}#zoom.shop #zx:hover{background:var(--ink)}}
/* מקרוב / close-up */
#zoom>img,#zroom{cursor:zoom-in}#big{position:fixed;inset:0;z-index:5;background:#15171d;overflow:hidden;touch-action:none;cursor:grab;user-select:none;-webkit-user-select:none}#big[hidden]{display:none}#big.drag{cursor:grabbing}
#zoom #big img{position:absolute;inset:0;width:100%;height:100%;max-width:none;padding:0;margin:0;object-fit:contain;filter:none;box-shadow:none;transform-origin:0 0;pointer-events:none}
#big div{position:absolute;bottom:max(18px,env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);display:flex;gap:10px}#zoom #big button{background:#fff;color:#12213F;border:2px solid #12213F;min-width:56px;padding:0 18px;white-space:nowrap}#zoom #big button:hover{background:#12213F;color:#fff;border-color:#fff}
/* כל הספרים / all books */
.cat{margin:44px 0 0;padding:0;list-style:none;display:grid}
.cat a{display:flex;flex-direction:column;text-decoration:none;color:var(--ink);height:100%}.cat a:hover{color:var(--ink)}
.cat img{filter:drop-shadow(0 8px 12px rgba(18,33,63,.34));transition:transform .25s}
.cat .tag{position:absolute;background:var(--red);color:#fff;font:1.375rem/1 Hand,cursive;padding:6px 12px 4px;transform:rotate(-4deg);z-index:2}
.cat li{position:relative}
.pager{display:flex;justify-content:space-between;gap:14px;margin-top:64px;padding-top:26px;border-top:2px solid var(--ink)}
.js .book:not(.on){display:none}.js .books{gap:0}
html:not(.js) .pager,html:not(.js) .back{display:none}
.grid .cat{grid-template-columns:repeat(4,minmax(0,1fr));gap:52px 34px}
.grid .cat img{aspect-ratio:5/7;object-fit:contain;object-position:50% 100%}
.grid .cat a:hover img{transform:translateY(-8px) rotate(-1.2deg)}
.grid .cat b{font:900 1.625rem/1.12 Dfus,Ruhl,serif;margin-top:20px;text-wrap:balance}
.grid .cat i{font:900 1.875rem/1 Dfus,Ruhl,serif;font-variant-numeric:lining-nums;color:var(--red);margin-top:auto;padding-top:10px}
.grid .cat .tag{top:16px;inset-inline-start:-6px}
.grid:not(.one) :is(.books,.back,.pager){display:none}.grid.one :is(.cat,#shop .top,#shop .lead){display:none}
.grid.one .books{margin-top:44px}.grid.one #shop{padding-top:34px}
html:not(.js) .books{display:grid!important}
.shelf .cat{grid-template-columns:repeat(6,minmax(0,1fr));gap:0;padding-top:24px}
.shelf .cat li{padding:0 11px 106px}
.shelf .cat li::after{content:"";position:absolute;inset:auto 0 76px;height:30px;background:linear-gradient(#6CCBEE 0 9px,#2E93BF 9px);box-shadow:0 12px 14px -6px rgba(18,33,63,.35)}
.shelf .cat{overflow-x:clip}.shelf .cat li:last-child::after{inset-inline-end:-100vw}
.shelf .cat a{justify-content:flex-end}
.shelf .cat img{position:relative;z-index:1;width:auto;max-width:100%;max-height:250px;margin-inline:auto;transform-origin:50% 100%}
.shelf .cat a:hover img{transform:translateY(-12px)}.shelf .cat a[aria-current] img{transform:translateY(-20px) scale(1.07)}
.shelf .cat b{position:absolute;inset-inline:4px;top:calc(100% - 58px);text-align:center;font:700 1.0625rem/1.2 Heebo,Arial,sans-serif;text-wrap:balance}.shelf .cat a[aria-current] b{color:var(--red)}
.shelf .cat i{position:absolute;z-index:2;bottom:66px;left:50%;transform:translateX(-50%) rotate(-2deg);background:var(--sun);font:900 1.375rem/1 Dfus,Ruhl,serif;padding:7px 13px 6px;box-shadow:0 3px 6px rgba(18,33,63,.3)}
.shelf .cat a[aria-current] i{background:var(--red);color:#fff}
.shelf .cat .tag{bottom:120px;inset-inline-start:0}
.shelf .back{display:none}.shelf .books{margin-top:44px;scroll-margin-top:96px}
.shelf #shop .top{font-size:clamp(3rem,7vw,5.5rem)}.shelf #shop .kind{font-size:clamp(1.75rem,3.4vw,2.5rem);margin-top:6px}.shelf #shop .lead{margin-top:10px}
@media(max-width:900px){.grid .cat{grid-template-columns:repeat(2,minmax(0,1fr));gap:36px 20px}.grid .cat b{font-size:1.3125rem;margin-top:14px}.grid .cat i{font-size:1.5rem}
.shelf .cat{grid-template-columns:repeat(3,minmax(0,1fr));margin-top:20px}.shelf .cat li{padding:0 6px 104px}.shelf .cat img{max-height:158px}.shelf .cat li::after{bottom:78px;height:28px}.shelf .cat i{bottom:71px;font-size:1.125rem;padding:5px 9px 4px}.shelf .cat b{top:calc(100% - 64px);font-size:.9375rem}.shelf .cat .tag{bottom:114px;font-size:1.0625rem;padding:5px 8px 3px}.shelf .cat a[aria-current] img{transform:translateY(-10px) scale(1.04)}}
@media(max-width:480px){.pager .btn{padding:10px 14px;font-size:1rem}}
.empty{aspect-ratio:4/3;display:grid;place-items:center;text-align:center;padding:20px;border:2px dashed var(--ink)}
.how{background:var(--sun)}
@media(max-width:760px){.book{grid-template-columns:minmax(0,1fr)}}
#shop{background:#6CC4E0 url(img/tzfat.jpg) 50% 0/cover}
#shop .kind,.shelf .cat a[aria-current] b,.book .pub{color:var(--ink)}
.shelf .cat li::after{background:linear-gradient(#fff 0 9px,#12477A 9px)}
.book{background:#fff;padding:clamp(22px,4vw,56px);box-shadow:0 14px 34px rgba(18,33,63,.2)}.pager{border:0;margin-top:26px;padding-top:0}.pager .btn{background:#fff}.pager .btn:hover{background:var(--ink)}
.btn.line:hover{background:var(--ink)}
#art{background:#FBFAF7;color:var(--ink)}
.tools{display:flex;flex-wrap:wrap;gap:14px 18px;align-items:end;margin-top:36px;padding:18px 0;border-block:1px solid #C9CCD3}.tools label{display:grid;gap:4px;font-size:1rem;font-weight:700}
.tools select{font:1.0625rem Heebo,Arial,sans-serif;min-height:48px;min-width:170px;padding:0 12px;border:1px solid var(--ink);border-radius:4px;background:#fff;color:var(--ink)}#pn{margin:0;margin-inline-start:auto;align-self:center}
.wall{list-style:none;margin:36px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:52px 36px}.wall[hidden],.wall li[hidden],#more[hidden],#none[hidden]{display:none}
.wall .z{display:flex;align-items:center;justify-content:center;width:100%;aspect-ratio:1/1;padding:9%;border:0;background:#ECEBE6;cursor:pointer}.wall .z img{max-width:100%;max-height:100%;width:auto;height:auto;box-shadow:0 1px 2px rgba(18,33,63,.35),0 12px 22px rgba(18,33,63,.28);transition:transform .25s}.wall .z:hover img{transform:scale(1.025)}
.wall h3{font:900 1.5rem/1.2 Dfus,Ruhl,serif;margin:16px 0 2px}.wall p{margin:0;font-size:1.0625rem}.wall .pp{font-weight:700;font-size:1.25rem;margin-top:4px}.wall .ask{font-size:1.0625rem;font-weight:400}
#more{margin-top:44px;border:0;font:700 1.125rem Heebo,Arial,sans-serif;cursor:pointer}#none{margin:36px 0 0;font-size:1.25rem}
@media(prefers-reduced-motion:reduce){.wall .z img{transition:none}}
@media(max-width:700px){.wall{grid-template-columns:repeat(2,minmax(0,1fr));gap:32px 14px}.wall .z{padding:7%}.wall h3{font-size:1.25rem;margin-top:10px}.tools label{flex:1 1 40%}.tools select{min-width:0;width:100%}body{padding-bottom:0}#a11y{bottom:18px}}
.extra{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(340px,100%),1fr));gap:28px;margin-top:56px}.extra>div{clip-path:var(--jag);padding:42px 36px;display:flex;flex-direction:column;align-items:start;gap:14px;color:var(--ink)}.extra .btn{margin-top:auto}
</style>
"""
ZOOM = """/* הגדלת תמונה / enlarge */
/* חנות הציורים / painting shop: filter, sort, load more */
const all=[...document.querySelectorAll('#wall li')],STEP=12;let hits=all,upto=STEP;
function shelf(){const [a,b]=$('fp').value.split('-').map(Number),[c,d]=$('fs').value.split('-').map(Number),o=$('fo').value;
  hits=all.filter(l=>{const p=+l.dataset.p,m=+l.dataset.m;return(!b||(p&&p>a&&p<=b))&&(!d||(m&&m>c&&m<=d))});
  if(o)hits=[...hits].sort((x,y)=>(+x.dataset.p||9e9*(+o))*(+o)-(+y.dataset.p||9e9*(+o))*(+o));
  all.forEach(l=>l.hidden=true);hits.forEach((l,i)=>{l.hidden=i>=upto;$('wall').append(l)});
  $('more').hidden=hits.length<=upto;$('none').hidden=hits.length>0;$('pn').textContent=$('pn').dataset.t.replace('#',hits.length)}
['fp','fs','fo'].forEach(i=>$(i).onchange=()=>{upto=STEP;shelf()});
$('more').onclick=()=>{const n=upto;upto+=STEP;shelf();hits[n].querySelector('.z').focus({preventScroll:true})};shelf();
/* הציור על הקיר, לפי הגודל / the painting on a wall, to scale (cm) */
function room(on){$('zoom').classList.toggle('room',on);$('zr').setAttribute('aria-pressed',on);hang()}
function hang(){const z=$('zoom');if(!z.classList.contains('room'))return;const R=$('zroom'),W=R.clientWidth,H=R.clientHeight,b=zs[za],k=Math.min(W/330,H/275),i=R.querySelector('img'),v=R.querySelector('svg'),w=b.dataset.w*k,t=b.querySelector('img'),h=w*t.height/t.width;
  i.src=t.src;i.style.width=w+'px';i.style.left=(W-w)/2+'px';i.style.top=H*.9-(108*k)-h+'px';
  v.style.width=210*k+'px';v.style.left=(W-210*k)/2+'px';v.style.top=H*.9-84*k+'px'}
$('zr').onclick=()=>room(!$('zoom').classList.contains('room'));addEventListener('resize',()=>$('zoom').open&&hang());
const zd=$('zoom'),zi=zd.querySelector('img');let zs=[],za=0,zx=null;
/* small picture on the page, full one when enlarged; a picture that fails is asked for once more, from its other file */
const full=i=>i.src.replace('/img/s/','/img/');
function again(i){if(i.dataset.r||!i.src.includes('/img/s/'))return;i.dataset.r=1;setTimeout(()=>{i.src=full(i)+'&r=1'},600)}
addEventListener('error',e=>{if(e.target.tagName==='IMG')again(e.target)},true);
document.querySelectorAll('main img').forEach(i=>{if(i.complete&&!i.naturalWidth&&i.loading!=='lazy')again(i)});
function show(n){za=(n+zs.length)%zs.length;const i=zs[za].querySelector('img');const f=full(i),b=new Image();zi.src=i.src;zi.alt=i.alt;b.onload=()=>{if(zs[za].querySelector('img')===i)zi.src=f};b.src=f;
  $('zcap').innerHTML=zs[za].dataset.cap||'';zd.classList.toggle('dim',!!zs[za].dataset.w);if(!zs[za].dataset.w)room(false);else hang();$('zn').textContent=(za+1)+' / '+zs.length;
  [1,-1].forEach(d=>{new Image().src=full(zs[(za+d+zs.length)%zs.length].querySelector('img'))})}
document.querySelectorAll('.z').forEach(b=>b.onclick=()=>{const shop=b.closest('.wall');zs=shop?hits.map(l=>l.querySelector('.z')):[...b.closest('.book').querySelectorAll('.z')];zd.classList.toggle('shop',!!shop);room(false);zd.classList.toggle('solo',zs.length<2);zd.showModal();show(zs.indexOf(b))});
/* מקרוב: לחיצה מקרבת, גרירה מזיזה, צביטה וגלגלת / close-up: click zooms, drag moves, pinch and wheel */
const big=$('big'),bi=big.querySelector('img'),MAX=5;let bs=1,bx=0,by=0,pts=new Map(),moved=0,gap=0;
function put(){const W=innerWidth,H=innerHeight,a=(bi.naturalWidth||1)/(bi.naturalHeight||1),w=Math.min(W,H*a),h=w/a;
  const lim=(p,L,l)=>l*bs<=L?L*(1-bs)/2:Math.min(-(L-l)/2*bs,Math.max(L-(L+l)/2*bs,p));bx=lim(bx,W,w);by=lim(by,H,h);bi.style.transform=`translate(${bx}px,${by}px) scale(${bs})`}
function zoomAt(n,x,y){n=Math.min(MAX,Math.max(1,n));bx=x-(x-bx)*n/bs;by=y-(y-by)*n/bs;bs=n;put()}
function openBig(fx=.5,fy=.5){const i=zs[za].querySelector('img');bs=1;bx=by=0;pts.clear();bi.alt=i.alt;bi.src=zi.src;big.hidden=false;
  const go=()=>{const W=innerWidth,H=innerHeight,a=bi.naturalWidth/bi.naturalHeight,w=Math.min(W,H*a),h=w/a;bs=2;bx=W/2-((W-w)/2+fx*w)*2;by=H/2-((H-h)/2+fy*h)*2;put()};
  bi.onload=()=>{bi.onload=null;go()};const f=full(i);if(bi.src!==f)bi.src=f;$('bx').focus()}
function closeBig(){big.hidden=true;$('zb').focus()}
zi.onclick=e=>{const b=zi.getBoundingClientRect(),a=zi.naturalWidth/zi.naturalHeight,w=Math.min(b.width,b.height*a),h=w/a,c=v=>Math.min(1,Math.max(0,v));openBig(c((e.clientX-b.left-(b.width-w)/2)/w),c((e.clientY-b.top-(b.height-h)/2)/h))};
$('zb').onclick=$('zroom').onclick=()=>openBig();$('bx').onclick=closeBig;
$('bin').onclick=()=>zoomAt(bs*1.5,innerWidth/2,innerHeight/2);$('bout').onclick=()=>zoomAt(bs/1.5,innerWidth/2,innerHeight/2);
zd.addEventListener('cancel',e=>{if(!big.hidden){e.preventDefault();closeBig()}});
function bigKey(e){const k={ArrowLeft:[90,0],ArrowRight:[-90,0],ArrowUp:[0,90],ArrowDown:[0,-90]}[e.key];if(k){e.preventDefault();bx+=k[0];by+=k[1];put()}else if(e.key==='+'||e.key==='=')$('bin').click();else if(e.key==='-')$('bout').click()}
['touchstart','touchend'].forEach(t=>big.addEventListener(t,e=>e.stopPropagation(),{passive:true}));
big.onwheel=e=>{e.preventDefault();zoomAt(bs*Math.exp(-e.deltaY*.002),e.clientX,e.clientY)};
const far=()=>{const [a,b]=[...pts.values()];return Math.hypot(a[0]-b[0],a[1]-b[1])};
big.onpointerdown=e=>{if(e.target.closest('button'))return;big.setPointerCapture(e.pointerId);pts.set(e.pointerId,[e.clientX,e.clientY]);if(pts.size===1)moved=0;if(pts.size===2){gap=far();moved=99}big.classList.add('drag')};
big.onpointermove=e=>{const p=pts.get(e.pointerId);if(!p)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];pts.set(e.pointerId,[e.clientX,e.clientY]);
  if(pts.size===1){moved+=Math.abs(dx)+Math.abs(dy);bx+=dx;by+=dy;put()}else if(pts.size===2){const g=far(),[a,b]=[...pts.values()];bx+=dx/2;by+=dy/2;zoomAt(bs*g/(gap||g),(a[0]+b[0])/2,(a[1]+b[1])/2);gap=g}};
big.onpointerup=big.onpointercancel=e=>{if(!pts.delete(e.pointerId))return;if(!pts.size){big.classList.remove('drag');if(moved<8&&e.type==='pointerup')zoomAt(bs>1.05?1:2.5,e.clientX,e.clientY)}};
addEventListener('resize',()=>big.hidden||put());
const fwd=root.dir==='rtl'?-1:1;
$('znext').onclick=()=>show(za+1);$('zprev').onclick=()=>show(za-1);$('zx').onclick=()=>zd.close();
zd.onclick=e=>{if(e.target===zd)zd.close()};
zd.onkeydown=e=>{if(!big.hidden)return bigKey(e);const d={ArrowRight:fwd,ArrowLeft:-fwd}[e.key];if(d){e.preventDefault();show(za+d)}};
zd.addEventListener('touchstart',e=>{zx=e.touches.length===1?[e.touches[0].clientX,e.touches[0].clientY]:null},{passive:true});
zd.addEventListener('touchend',e=>{if(!zx)return;const t=e.changedTouches[0],x=t.clientX-zx[0],y=t.clientY-zx[1];zx=null;if(zs.length>1&&Math.abs(x)>50&&Math.abs(x)>1.5*Math.abs(y))show(za+(x<0?fwd:-fwd))});
"""
PICK = """/* בחירת ספר / choosing a book */
const books=[...document.querySelectorAll('.book')],cat=document.querySelector('.cat');let from=0;
function pick(first){
  const grid=root.classList.contains('grid');let i=books.findIndex(b=>b.id===location.hash.slice(1));const asked=i>=0;
  if(!asked&&!grid){if(!first)return;i=0}
  if(asked&&grid&&!root.classList.contains('one'))from=scrollY;
  root.classList.toggle('one',grid&&asked);
  books.forEach((b,n)=>b.classList.toggle('on',n===i));
  cat.querySelectorAll('a').forEach((a,n)=>n===i?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'));
  const at=(i+books.length)%books.length;
  $('prev').href='#'+books[(at+books.length-1)%books.length].id;$('next').href='#'+books[(at+1)%books.length].id;
  if(asked)scrollTo({top:grid?0:document.querySelector('.books').getBoundingClientRect().top+scrollY-96,behavior:grid?'instant':'smooth'});
  else if(!first)scrollTo({top:from,behavior:'instant'});
}
if($('all'))$('all').onclick=e=>{e.preventDefault();history.pushState(null,'',location.pathname+location.search);pick()};
addEventListener('hashchange',()=>pick());addEventListener('popstate',()=>pick());pick(true);
"""
def label(b, l, t): return b['tag'][l] if b.get('tag') else t['last'] if b.get('last') else ''
def catalog(l, t):
    li = ''
    for b in BOOKS:
        f, w, h = b['img']; tag = f'<span class="tag">{label(b, l, t)}</span>' if label(b, l, t) else ''
        li += f'<li><a href="#{b["id"]}">{tag}<img src="{small(f)}" width="{w}" height="{h}" alt=""><b>{b[l][0]}</b><i>' + (f'₪{b["price"]}' if b['price'] else t['ask']) + '</i></a></li>\n'
    return f'<ul class="cat" aria-label="{t["all"]}">\n{li}</ul>'
def welcome(l, t, m):
    """The entrance: who this is, and one door to the books and one to the paintings. Counts and lowest prices follow the lists."""
    covers = [next(b for b in BOOKS if b['id'] == i) for i in ('bereshit', 'tzinorot', 'talsam')]
    bk = ''.join(f'<img src="{small(b["img"][0])}" width="{b["img"][1]}" height="{b["img"][2]}" alt="">' for b in covers)
    pt = ''.join(f'<img src="{small(f"art{n}.webp")}" width="{w}" height="{h}" alt="">' for k in ('20', '55', '12') for n, w, h in ART if n == k)
    low = min(p for d in PAINT.values() for _, _, p in d['sizes'] if p)
    door = lambda c, to, pics, name, n, go: f'<a class="door {c}" href="#{to}"><span class="pics">{pics}</span><span class="say"><b>{name}</b><span>{n}</span><i class="btn">{go}</i></span></a>'
    return f'''<section id="home"><div class="in"><h1>{t["h"]}</h1><p class="who">{m["w1"]}</p>
<div class="doors">{door("bk", "shop", bk, m["d1"], m["n1"].format(len(BOOKS), min(b["price"] for b in BOOKS if b["price"])), m["g1"])}{door("pt", "art", pt, m["d2"], m["n2"].format(len(ART), low), m["g2"])}</div></div></section>
'''
def one(pat, s):
    m = re.search(pat, s, re.S); assert m, pat; return m.group(0)
def who(l, m):
    """For Google: the site, the artist and his paintings. Our own estimates (est) go without a size or a price."""
    a = {'@type': 'Person', '@id': SITE + '#artist', 'name': m['by1'], 'alternateName': 'Avraham Guy' if l == 'he' else 'אברהם גיא', 'jobTitle': 'אמן, צייר ויוצר נובלות גרפיות' if l == 'he' else 'Artist, painter and graphic novelist', 'url': SITE, 'sameAs': ['https://www.instagram.com/avrahamguy.art/']}
    out = [{'@type': 'WebSite', 'name': m['sn'], 'alternateName': ['אברהם גיא אמנות', 'אברהם גיא', 'Avraham Guy Art'], 'url': SITE}, a]
    for n, w, h in ART:
        d = PAINT[n]; v = {'@type': 'VisualArtwork', 'name': d[l], 'artform': 'ציור' if l == 'he' else 'Painting', 'image': f'{SITE}img/art{n}.webp', 'creator': {'@id': a['@id']}}
        if n not in NO_MEDIUM: v['artMedium'] = MEDIUM[l]
        c = next((cm(en) for _, en, _ in d['sizes'] if cm(en)), None); price = next((p for _, _, p in d['sizes'] if p), None)
        if c and not d.get('est'): v['width'], v['height'] = f'{c[0]} cm', f'{c[1]} cm'
        if price and not d.get('est'): v['offers'] = {'@type': 'Offer', 'price': price, 'priceCurrency': 'ILS', 'url': SITE + '#art'}
        out.append(v)
    return {'@context': 'https://schema.org', '@graph': out}
def sitemap():
    """Both pages and, for Google Images, every book cover and painting."""
    pics = [b['img'][0] for b in BOOKS] + [f'art{n}.webp' for n, _, _ in ART]
    im = ''.join(f'<image:image><image:loc>{SITE}img/{f}</image:loc></image:image>' for f in pics)
    alt = f'<xhtml:link rel="alternate" hreflang="he" href="{SITE}"/><xhtml:link rel="alternate" hreflang="en" href="{SITE}en.html"/>'
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:xhtml="http://www.w3.org/1999/xhtml">' + ''.join(f'<url><loc>{u}</loc>{alt}{im}</url>' for u in (SITE, SITE + 'en.html')) + '</urlset>\n', 'utf8')
def small(f):
    """The light copy (900px at most) that the page itself shows. Made here when missing: after changing a picture, delete its copy in img/s."""
    from PIL import Image
    a, b = ROOT/'img'/f, ROOT/'img'/'s'/f
    if not b.exists():
        b.parent.mkdir(exist_ok=True); im = Image.open(a).convert('RGB'); im.thumbnail((900, 900), Image.LANCZOS); im.save(b, quality=80, method=6)
    return f'img/s/{f}?v=5'
def zoom(f, w, h, alt, t, lazy=' loading="lazy"', cap=''):
    return f'<button type="button" class="z"{cap and f' data-cap="{html.escape(cap)}"'} aria-label="{t["zoom"]}: {alt}"><img src="{small(f)}" width="{w}" height="{h}"{lazy} alt="{alt}"></button>'
def cm(en):
    m = re.match(r'([\d.]+) (m|cm) wide, ([\d.]+) (m|cm) high', en)
    return m and [round(float(m[a]) * (100 if m[a+1] == 'm' else 1)) for a in (1, 3)]
def wa(text): return f'https://wa.me/{WA}?text=' + urllib.parse.quote(text) if WA else ORDER
def order(name, price, m, kind=''):
    """Where an order button leads: WhatsApp with a ready message that names the painting, or the book when kind is 'b'."""
    text = (m[kind + 'wab'] if price else m[kind + 'waq']).format(name, f'₪{price:,}' if price else '')
    return wa(text)
def painting(n, i, w, h, l, t, m):
    """One card in the shop, and in data-cap the text of its page. A painting without a price says so and leads to a question."""
    d = PAINT.get(n, {}); name = html.escape(d[l]) if d else f'{m["pno"]} {i}'
    rows = d.get('sizes', []); price = next((p for _, _, p in rows if p), None); size = next((cm(en) for _, en, _ in rows if cm(en)), None)
    med = '' if n in NO_MEDIUM else f'<span>{MEDIUM[l]}</span>'
    cap = f'<b>{name}</b><span>{m["by1"]}</span>{med}' + ''.join(f'<span>{he if l == "he" else en}</span>' for he, en, _ in rows)
    cap += (f'<span class="zp">₪{price:,}</span>' if price else f'<span class="zq">{m["soon"]}</span>') + f'<a class="btn" href="{order(html.unescape(name), price, m)}">{m["order"] if price else m["askp"]}</a><small>{m["sayw"] if WA else m["say"]}</small>' + (f'<small>{m["est"]}</small>' if d.get('est') else '')
    btn = zoom(f'art{n}.webp', w, h, f'{name}, {m["by1"]}', t, cap=cap)
    if size: btn = btn.replace('class="z"', f'class="z" data-w="{size[0]}"', 1)
    line = f'<p><bdi dir="ltr">{size[0]}×{size[1]}</bdi> {m["cm"]}</p>' if size else ''
    pp = f'<p class="pp">₪{price:,}</p>' if price else f'<p class="pp ask">{m["soon"]}</p>'
    return f'<li data-p="{price or ""}" data-m="{max(size) if size else ""}">{btn}<h3>{name}</h3>{line}{pp}</li>'
def pick(i, name, opts): return f'<label>{name}<select id="{i}">' + ''.join(f'<option value="{v}">{x}</option>' for v, x in opts) + '</select></label>'
def toolbar(m):
    return '<div class="tools">' + pick('fp', m['fp'], (('', m['any']), ('0-2000', m['p1']), ('2000-3000', '₪2,001–₪3,000'), ('3000-999999', m['p3']))) + pick('fs', m['fs'], (('', m['any']), ('0-60', m['s1']), ('60-100', m['s2']), ('100-9999', m['s3']))) + pick('fo', m['fo'], (('', m['o0']), ('1', m['o1']), ('-1', m['o2']))) + f'<p id="pn" role="status" data-t="{m["count"]}"></p></div>'
def peek(b, l, t):
    if not b.get('more'): return ''
    lis = ''.join('<li>'+zoom(f, w, h, he if l == 'he' else en, t)+'</li>' for f, w, h, he, en in b['more'])
    return f'<div class="peek"><p class="hand">{t["inside"]}</p><ul>{lis}</ul></div>'
def book(b, l, t, i):
    name, sub, pub = b[l]
    pub = pub and f'<p class="pub">{pub}</p>'
    desc = f'<p class="desc">{b["desc"][l]}</p>' if b.get('desc') else ''
    if b['img']:
        f, w, h = b['img']; pic = zoom(f, w, h, f'{t["cover"]} {name}', t, '')
    else: pic = f'<div class="empty hand">{t["photo"]}</div>'
    price = f'<p class="price">₪{b["price"]}</p>' if b['price'] else f'<p class="price soon">{t["ask"]}</p>'
    if label(b, l, t): price = f'<p class="last">{label(b, l, t)}</p>' + price
    col = ('var(--blue)', 'var(--red)', 'var(--sun)')[i % 3]
    return f'''<li class="book" id="{b['id']}"><div class="layer"><div class="scrap" style="background:{col};width:62%;height:70%;top:-26px;left:-20px;transform:rotate(-5deg)"></div><div class="scrap dots" style="width:32%;height:34%;bottom:-24px;right:-14px;transform:rotate(6deg)"></div><figure class="pic" style="--r:1.4deg">{pic}</figure></div>
<div><h2>{name}</h2><p class="sub">{sub}</p>{pub}{desc}{price}<a class="btn" href="{order(html.unescape(re.sub("<[^>]+>", "", b[l][0])), b["price"], MORE[l], "b")}">{t["buy"]}</a>{peek(b, l, t)}</div></li>'''
def plain(x): return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', x))).strip()
def data(l, t):
    """Book list for search engines (schema.org), always the same names and prices as the page."""
    items = []
    for i, b in enumerate(BOOKS, 1):
        p = {'@type': ['Product', 'Book'], 'name': re.sub('[\u0591-\u05c7]', '', b[l][0]), 'url': f'{SITE}{t["out"]}#{b["id"]}', 'inLanguage': 'he',
             'image': f'{SITE}img/{b["img"][0]}?v=2', 'description': plain(b[l][1] + '. ' + (b['desc'][l] if b.get('desc') else ''))[:600]}
        if b['price']: p['offers'] = {'@type': 'Offer', 'price': b['price'], 'priceCurrency': 'ILS', 'availability': 'https://schema.org/' + ('LimitedAvailability' if b.get('last') else 'InStock'), 'url': p['url']}
        items.append({'@type': 'ListItem', 'position': i, 'item': p})
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'ItemList', 'name': t['title'], 'itemListElement': items}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>\n'

R = lambda n: (ROOT/'tools'/n).read_text('utf8')
for l, t in TXT.items():
    m = MORE[l]; url = SITE if l == 'he' else SITE+'en.html'
    nav = ''.join(f'<a href="#{i}">{x}</a>' for i, x in m['nav'])
    wall = ''.join(painting(n, i, w, h, l, t, m) for i, (n, w, h) in enumerate(ART, 1))
    cards = ''.join(f'<div style="background:var(--{c})"><h3>{a}</h3><p>{p}</p><a class="btn" href="{wa(x)}">{b}</a></div>' for (c, a, p, b), x in zip(m['cards'][1:], m['cardw']))
    page = f'''<!DOCTYPE html>
<html class="{LAYOUT}" lang="{l}" dir="{'rtl' if l == 'he' else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t["title"]}</title>
<meta name="description" content="{t["desc"]}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="he" href="{SITE}"><link rel="alternate" hreflang="en" href="{SITE}en.html">
<meta property="og:type" content="website"><meta property="og:title" content="{t["title"]}"><meta property="og:description" content="{MORE[l]["og"]}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="{m["sn"]}">
<meta property="og:image" content="{SITE}img/share-{l}.jpg"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:alt" content="{t["title"]}"><meta property="og:locale" content="{"he_IL" if l == "he" else "en_US"}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="img/icon-a-48.png"><link rel="apple-touch-icon" href="img/icon-a-180.png"><meta name="theme-color" content="#6CC4E0">
{data(l, t)}<script type="application/ld+json">{json.dumps(who(l, m),ensure_ascii=False).replace("</","<" + chr(92) + "/")}</script>
<script>{R("show-gate.js").strip()}</script>
{R("base.css.html")}<style>
{R("show.css")}</style>
</head>
<body>
<div id="show"></div><script>
{R("show.js")}</script>
<a class="skip" href="#main">{m["skip"]}</a>
<header><a class="name" href="#main">{t["h"]}</a><nav id="nav" aria-label="{m["menu"]}">{nav}</nav><a class="lang" href="{t["other"]}" hreflang="{m["lang"][0]}" lang="{m["lang"][0]}">{m["lang"][1]}</a>
<button id="burger" type="button" aria-label="תפריט / Menu" aria-expanded="false" aria-controls="nav"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><path d="M2 5h20M2 12h20M2 19h20"/></svg></button></header>
<main id="main" tabindex="-1">
{CSS}{welcome(l, t, m)}<section id="shop"><div class="in"><h2 class="top">{m["books"]}</h2><p class="kind">{t["kind"]}</p>
{catalog(l, t)}
<ul class="books">
{chr(10).join(book(b, l, t, i) for i, b in enumerate(BOOKS))}
</ul>
<div class="pager"><a class="btn line" id="prev" href="#">{t["prev"]}</a><a class="btn line" id="next" href="#">{t["next"]}</a></div></div></section>
<section id="art"><div class="in"><div class="two" style="align-items:end"><h2>{m["art"]}</h2><p style="font-size:1.25rem">{m["artp"]}</p></div>
{toolbar(m)}<ul class="wall" id="wall">{wall}</ul><p id="none" hidden>{m["none"]}</p><button class="btn" id="more" type="button">{m["allart"]}</button>
<div class="extra">{cards}</div></div></section>
<section id="author"><div class="in two" style="align-items:start"><h2>{t["about"]}</h2><p>{t["bio"]}</p></div></section>
<section id="order" class="how t" style="--tear:url(img/tear-paper.svg)"><div class="in two"><h2>{t["how"]}</h2><p style="font-size:1.25rem">{t["steps"]}</p></div></section>
</main>
<dialog id="zoom"><img src="img/{BOOKS[0]['img'][0]}?v=2" alt=""><button type="button" class="go" id="zprev" aria-label="{m["zp"]}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" aria-hidden="true"><path d="M8 3l9 9-9 9"/></svg></button><button type="button" class="go" id="znext" aria-label="{m["znx"]}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" aria-hidden="true"><path d="M16 3l-9 9 9 9"/></svg></button><div id="zroom" aria-hidden="true"><svg viewBox="0 0 210 84" aria-hidden="true"><path d="M20 76h6v8h-6zM184 76h6v8h-6z" fill="#4A3524"/><rect x="14" y="4" width="182" height="56" rx="9" fill="#5B7183"/><path d="M105 8v44" stroke="#49606F" stroke-width="1.5"/><rect x="18" y="40" width="86" height="22" rx="6" fill="#6C8496"/><rect x="106" y="40" width="86" height="22" rx="6" fill="#6C8496"/><rect x="12" y="58" width="186" height="20" rx="5" fill="#526878"/><rect x="0" y="26" width="24" height="52" rx="9" fill="#637B8D"/><rect x="186" y="26" width="24" height="52" rx="9" fill="#637B8D"/></svg><img src="img/{BOOKS[0]['img'][0]}?v=2" alt=""></div><div class="zbar"><div id="zcap" aria-live="polite"></div><span id="zn" dir="ltr"></span><button type="button" id="zb">{m["near"]}</button><button type="button" id="zr" aria-pressed="false">{m["rm"]}</button><button type="button" id="zx">{t["close"]}</button></div><div id="big" hidden><img src="data:," alt=""><div><button type="button" id="bin" aria-label="{m["zin"]}">+</button><button type="button" id="bout" aria-label="{m["zout"]}">−</button><button type="button" id="bx">{m["back"]}</button></div></div></dialog>
<footer><span>{t["h"]}</span><a href="{IG}">{m["ig"]}</a><button type="button" id="stmt">{m["stmt"]}</button><a href="#main">{m["top"]}</a><a id="replay" href="#main" onclick="event.preventDefault();opening()">{m["again"]}</a><p>{m["by"]} <a href="https://avihaydigital.com/">{m["me"]}</a></p></footer>
{R(f"panel-{l}.html").replace("{IG}", IG)}
<script>
{{
const $=i=>document.getElementById(i), root=document.documentElement;
{ZOOM}{PICK}{R("menu.js")}}}
</script>
</body>
</html>
'''
    (ROOT/t['out']).write_text(page, 'utf8'); print(t['out'], len(page))
sitemap()
