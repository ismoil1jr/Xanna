# ============================================
# ai/management/commands/load_motivations.py
# ============================================
# Django management command to load motivations

from django.core.management.base import BaseCommand
from ai.models import Motivation


class Command(BaseCommand):
    """100 ta motivatsiya yuklash (ayollar uchun)"""
    
    help = 'Load 100 sample motivations for women'
    
    def handle(self, *args, **kwargs):
        motivations = [
            # AYOLLAR UCHUN - GO'ZALLIK (20 ta)
            {'text': 'Sen ajoyib ayolsan! Go\'zalliging ichingdan kelib chiqadi. Tabassumingni unutma!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Har bir ayol o\'ziga xos go\'zal. Sen ham shunday! O\'zingni sev va qadrla.', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Go\'zallik - bu tashqi emas, ichki nur. Sening nuringni hech narsa so\'ndira olmaydi!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Sen tabiiy chiroylisan. Ortiqcha bezaklar senga kerak emas, sen o\'zing mukammmalsan!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Tabassumingdagi samimiylik - eng go\'zal bezak. Kulib yur!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Sen noyob gulsan. Dunyoda senga o\'xshash ikkinchisi yo\'q!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Senning kayfiyating - sening eng chiroyli ziynatingdir. Doim baxtli bo\'l!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Go\'zallik - bu o\'z-o\'zingni qabul qilishdan boshlanadi. Sen mukammalsan!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Ko\'zlaringdagi nur dunyoning istalgan qimmatligi emas. Uni yo\'qotma!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Har bir ayol - san\'at asari. Sen ham shunday ajoyibsan!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Sening kuchingni his etish - eng go\'zal tuyg\'u. Kuchli bo\'l!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Tabiatdan olgan go\'zalligingni qadrla. Inson qo\'li yaratgan narsa emas!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Sog\'lom tanang - eng go\'zal tanang. O\'zingga g\'amxo\'rlik qil!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Yoshlikni saqlamoq uchun - baxtli yashash kifoya!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Sen o\'z-o\'zingning eng yaxshi versiyasisan. Buni unutma!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Go\'zallik yoshda emas, ruhda. Sening ruhingni hech narsa keksaytira olmaydi!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Tabiatingdagi mehribonlik - eng yoqimli hiddir. Uni saqlang!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Qadringni biladigan odamlar uchun sen - eng qimmatli marjonsan!', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Har kuni oynaga qarab o\'zingga ayt: "Men go\'zalman va bunga loyiqman!"', 'gender': 'female', 'category': 'beauty'},
            {'text': 'Sening energiyangni his qilganlar baxtiyor. Energiyangni tarqat!', 'gender': 'female', 'category': 'beauty'},
            
            # AYOLLAR UCHUN - KUCH (20 ta)
            {'text': 'Kuchli ayol bo\'lish - bu kamchilikni tan olish va undan o\'rganish.', 'gender': 'female', 'category': 'strength'},
            {'text': 'Sen qila olmay turmaysiz degan narsa yo\'q. Faqat harakat qilishdan qo\'rqma!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Har bir qiyinchilik - yangi kuch manbai. Sen kuchliroq bo\'lib chiqasan!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Yiqilding deb o\'ylama, turish imkoniyatini oldingiz deb hisobla!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Kuchli ayol - bu hamma narsaga yes deydigani emas, kerakli joyda no deyadigani!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Sening ichingdagi kuch tog\'larni ko\'chirish uchun yetarli. Faqat ishon!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Har bir "men qila olaman" degan gap seni yanada kuchli qiladi!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Zaiflikni ko\'rsatish - bu kuchning belgisidir. Chin bo\'l!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Sening kuchingni sinash uchun hayot qiyinchiliklarni beradi. Qabul qil!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Kuchli ayol - mustaqil fikrlaydigani. O\'z yo\'lingni tanlang!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Har safar turganingda - yangi kuch olasan. Hech qachon taslim bo\'lma!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Sening kuchingni ta\'minlovchi - o\'z-o\'zingga bo\'lgan ishonchingdir!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Qo\'rquvni yengish - eng katta kuch. Sen buni qila olasan!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Kuchli ayol - bu boshqalarga yordam beradigan ayol. Mehribon bo\'l!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Har bir tanlanagn yo\'lingda o\'z kuchingni top. Sen kuchlisan!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Sening irodang - sening eng kuchli qurolingdir. Uni ishlatishni o\'rgan!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Kuchli bo\'lish uchun gimnastikaga borish shart emas. Ruhan kuchli bo\'l!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Har bir noto\'g\'ri qaror - tajriba. Tajribadan qo\'rqma!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Sening sabr-toqatingdan to\'kin olish mumkin. Sabrli bo\'l!', 'gender': 'female', 'category': 'strength'},
            {'text': 'Kuchli ayol - bu o\'z xatosini tan oladigan ayol. Chinakam bo\'l!', 'gender': 'female', 'category': 'strength'},
            
            # AYOLLAR UCHUN - BAXT (20 ta)
            {'text': 'Baxt - bu maqsad emas, yo\'l. Har qadam baxtdir!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Bugun senga berilgan kun - eng qimmatli sovg\'a. Uni baxorda o\'tkaz!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Baxtni izlash kerak emas, uni yaratish kerak. Boshla!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Sening tabassumingda butun dunyo yashiringan. Jilmayib tur!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Kichik narsalarga xursand bo\'lishni o\'rgan. Ular eng katta baxt!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Baxtli ayol - bu o\'z hayotini yaxshi ko\'radigan ayol. Hayotni sev!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Har bir yangi kun - yangi baxt. Qabul qiling uni!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Baxting boshqalarga bog\'liq emas. U faqat senda!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Minnatdorchilik - baxtning kaliti. Nimalaringni bor ekan, o\'yla!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Baxtli bo\'lish uchun ko\'p narsa kerak emas. Oddiy lahzalarni qadrlang!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Sening ichki tinchligingni hech narsa buza olmaydi. Tinch bo\'l!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Baxt - bu sevgi, salomatlik va do\'stlar. Hammasi senda bor!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Har kuni bir nimaga kulish - baxtning retsepti!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Baxting o\'lchami - sening qalbingdagi mehribon his!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Bugun baxtlimisiz? Bo\'lmasang, nimaga kutasan? Boshla!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Baxtli ayol - boshqalarni ham baxtli qiladigan ayol!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Sening kulgingda - boshqalarning shifo manbai. Kulishni davom ettir!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Baxt - bu hozirgi lahzani yashash. Hozir yashaing!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Sening ichki nurungni tarqatishda davom et. Sen yorug\'san!', 'gender': 'female', 'category': 'happiness'},
            {'text': 'Har qanday vaziyatda baxtni topish mumkin. Izla va top!', 'gender': 'female', 'category': 'happiness'},
            
            # AYOLLAR UCHUN - MUVAFFAQIYAT (20 ta)
            {'text': 'Muvaffaqiyat - bu kichik qadamlar majmui. Har kuni qadam qo\'y!', 'gender': 'female', 'category': 'success'},
            {'text': 'Sen bunga loyiqsan! O\'z qobiliyatingga ishon!', 'gender': 'female', 'category': 'success'},
            {'text': 'Muvaffaqiyat - bu yo\'lda qolish. Yo\'ldan chiqma!', 'gender': 'female', 'category': 'success'},
            {'text': 'Katta narsalar kichik ishlardan boshlanadi. Bugun boshlang!', 'gender': 'female', 'category': 'success'},
            {'text': 'Sen o\'z orzularingga erishish uchun hamma narsaga egasan!', 'gender': 'female', 'category': 'success'},
            {'text': 'Har bir muvaffaqiyat - avvalgi muvaffaqiyatingning davomi!', 'gender': 'female', 'category': 'success'},
            {'text': 'Muvaffaqiyatga erishish uchun - unga intilish yetarli!', 'gender': 'female', 'category': 'success'},
            {'text': 'Sen qila olasan! Faqat ishonch va harakat kerak!', 'gender': 'female', 'category': 'success'},
            {'text': 'Muvaffaqiyatli ayol - bu o\'z maqsadini biladigan ayol!', 'gender': 'female', 'category': 'success'},
            {'text': 'Har bir qiyinchilik - yangi imkoniyat. Qo\'l cho\'z!', 'gender': 'female', 'category': 'success'},
            {'text': 'Sening potentsialingni cheklovchi - faqat sening o\'zingsan!', 'gender': 'female', 'category': 'success'},
            {'text': 'Bugun qilgan ishingdan ertaga faxrlanasan. Ishlang!', 'gender': 'female', 'category': 'success'},
            {'text': 'Muvaffaqiyat - bu tayyorgarlik va imkoniyatning uchrashuvi!', 'gender': 'female', 'category': 'success'},
            {'text': 'Sen o\'z taqdiring yaratuvchisisiz. Bugun yara!', 'gender': 'female', 'category': 'success'},
            {'text': 'Katta orzular - katta muvaffaqiyatlar. Katta orzu qil!', 'gender': 'female', 'category': 'success'},
            {'text': 'Har bir yangi kun - yangi imkoniyat. Qo\'ldan boy berma!', 'gender': 'female', 'category': 'success'},
            {'text': 'Muvaffaqiyatga erishish uchun - birinchi qadam tashla!', 'gender': 'female', 'category': 'success'},
            {'text': 'Sen ajoyib narsalarga qodirsan. Faqat ishon!', 'gender': 'female', 'category': 'success'},
            {'text': 'Muvaffaqiyat - bu yo\'lda qolish va hech qachon taslim bo\'lmaslik!', 'gender': 'female', 'category': 'success'},
            {'text': 'Sening muvaffaqiyating - sening mehnatingning samarasi!', 'gender': 'female', 'category': 'success'},
            
            # AYOLLAR UCHUN - ISHONCH (20 ta)
            {'text': 'O\'zingga ishon! Sen bunga qodirsan!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Ishonch - muvaffaqiyatning asosi. Ishoning o\'zingizga!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Sen o\'zingni sevadigan odam bo\'l. Bu eng muhim sevgi!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Hech kim seni senga o\'xshatib sevolmaydi. Unikal bo\'l!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Ishonchli ayol - boshqalarga ham kuch beradigan ayol!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Sen kamchiliklaringni qabul qilgan odamsan. Bu - kuch!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'O\'z fikringni himoya qilishni o\'rgan. Sen haqsan!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Ishonch - bu amaliyot. Har kuni mashq qil!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Sen boshqalar fikridan mustaqilsan. O\'zing bo\'l!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Ichki kuchingga ishon. U hech qachon seni aldamaydi!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Ishonchli bo\'lish uchun - o\'zingni qabul qilish yetarli!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Sen mukammal bo\'lishing shart emas. Hozirgi holingda go\'zalsan!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Boshqalar fikri - ularning muammosi. Sen o\'z yo\'lingda yur!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Ishonch - ichdan kelib chiqadi. Ichingda qidiring!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Sen o\'z kuchingni his qil. U tobora kuchayadi!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Har safar "men qila olaman" deganda ishonching oshadi!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Ishonchli ayol - o\'z qarorlariga javobgarlikni oladigan ayol!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Sen o\'zingni sevmaguningizcha, boshqalar ham sevmaydi!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Ichki ovozingga quloq sol. U hech qachon aldamaydi!', 'gender': 'female', 'category': 'confidence'},
            {'text': 'Ishonch - bu har kuni o\'zingga aytilgan ijobiy gap!', 'gender': 'female', 'category': 'confidence'},
        ]
        
        # Load motivations
        for i, m in enumerate(motivations):
            Motivation.objects.create(
                text=m['text'],
                gender=m['gender'],
                category=m['category'],
                order=i,
                is_active=True
            )
        
        self.stdout.write(
            self.style.SUCCESS(f'✅ {len(motivations)} ta motivatsiya yuklandi!')
        )
        self.stdout.write(
            self.style.WARNING('Qolgan 400 ta motivatsiyani admin panelda qo\'shing!')
        )