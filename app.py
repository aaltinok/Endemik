import json
import re
import urllib.parse
import urllib.request
import warnings
from io import BytesIO

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components
from scipy import stats

warnings.filterwarnings("ignore")

st.set_page_config(page_title="Türkiye'de Tehdit Altındaki Türler", layout="wide")

TURLER = [
    {'ad': 'Kafkas Semenderi',
     'bil': 'Mertensiella caucasica',
     'bolge': 'Karadeniz',
     'endemik': False,
     'grup': 'Amfibi',
     'iller': ['Artvin', 'Rize', 'Trabzon', 'Giresun', 'Ordu', 'Gümüşhane', 'Bayburt', 'Kars'],
     'iucn': 'VU',
     'kaynaklar': [('Kurnaz, M. & Kutrup, B. (2019). New distribution data of the vulnerable Mertensiella caucasica from Gümüşhane, Turkey. Nature '
                    'Conservation Research 4(1): 109–111. doi:10.24189/ncr.2019.006',
                    'https://ncr-journal.bear-land.org/article/182'),
                   ('Amphibian Species of the World (AMNH): Mertensiella djanaschvilii / M. caucasica — Ordu, Giresun, Rize, Trabzon, Artvin, Kars, '
                    'Bayburt, Gümüşhane',
                    'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Salamandridae/Salamandrinae/Mertensiella/Mertensiella-djanaschvilii')],
     'no': 1,
     'tehdit': 'HES ve dere yatağı tahribatı; amfibi biyoindikatörü'},
    {'ad': 'Karadeniz Somonu',
     'bil': 'Salmo labrax',
     'bolge': 'Karadeniz',
     'endemik': False,
     'grup': 'Balık',
     'iller': ['Trabzon', 'Rize'],
     'iucn': 'LC',
     'kaynaklar': [('Freyhof, J., Yoğurtçuoğlu, B., Jouladeh-Roudbar, A., Kaya, C. (2025). Handbook of Freshwater Fishes of West Asia. De Gruyter, '
                    "Berlin/Boston: 641–643 (Salmo labrax, 'Black Sea trout')",
                    'https://tb.plazi.org/GgServer/html/C85F87D2FD24FD7128ABF924FD71FB63'),
                   ('FishBase: Salmo labrax Pallas, 1814 — IUCN LC (assessed 04 Nov 2022); S. trutta sinonimi önerisi (Kalaycı vd. 2018)',
                    'https://www.fishbase.org/summary/48205')],
     'no': 2,
     'tehdit': 'Akarsu kirliliği, aşırı avlanma ve bentler'},
    {'ad': 'Kuzey Anadolu Engereği',
     'bil': 'Vipera barani',
     'bolge': 'Karadeniz',
     'endemik': True,
     'grup': 'Sürüngen',
     'iller': ['Sakarya', 'Bolu', 'Zonguldak', 'Bursa', 'Ordu', 'Trabzon'],
     'iucn': 'NT',
     'kaynaklar': [('Gül, S. (2020). The most northeastern record of the Turkish endemic viper, Pelias barani (Böhme and Joger, 1984), from northeastern '
                    'Anatolia: two viper species in a valley. Amphibian & Reptile Conservation 14(3) [General Section]: 218–225 (e269).',
                    'https://amphibian-reptile-conservation.org/pdfs/Volume/Vol_14_no_3/ARC_14_3_%5BGeneral_Section%5D_218-225_e269.pdf'),
                   ('Avcı, A., Bozkurt, E., Akkaya, A., Üzüm, N., Olgun, K. (2021). On additional samples of Vipera berus barani Böhme and Joger, 1983. '
                    'Iğdır Üniversitesi Fen Bilimleri Enstitüsü Dergisi 11(3): 1725–1733.',
                    'https://dergipark.org.tr/en/download/article-file/1391752'),
                   ('Herpetozoa 25(3/4) (2013), Short note: New record of the rare Vipera barani (Zonguldak, Kozlu/Kozluk kaydı). Wien.',
                    'https://www.zobodat.at/pdf/HER_25_3_4_0183-0188.pdf')],
     'no': 3,
     'tehdit': 'Biyokaçakçılık ve orman tabanı mikro-habitat kaybı'},
    {'ad': 'Sivri Sümbül',
     'bil': 'Hyacinthella acutiloba',
     'bolge': 'İç Anadolu',
     'endemik': True,
     'grup': 'Bitki',
     'iller': ['Sivas'],
     'iucn': 'VU',
     'kaynaklar': [('Tekin, M. & Meriç, Ç. (2013). Morphological and anatomical investigations on endemic Hyacinthella acutiloba in Turkey [Türkçe: '
                    "Türkiye'ye endemik olan Hyacinthella acutiloba üzerinde morfolojik ve anatomik araştırmalar]. Biological Diversity and Conservation "
                    '6(1): 161–168 (Nisan 2013).',
                    'https://acikerisim.cumhuriyet.edu.tr:443/xmlui/handle/20.500.12418/2868'),
                   ('Türkiye Bitkileri Kırmızı Kitabı (Ekim, T. vd. 2000) — Bozkır ve Hadim (Konya) endemik bitkileri çalışması bu kaynağa dayanır '
                    '(DergiPark makalesi)',
                    'https://dergipark.org.tr/en/download/article-file/214835')],
     'no': 4,
     'tehdit': 'Alpin çayırların tahribi ve aşırı otlatma'},
    {'ad': 'Abant Alası',
     'bil': 'Salmo abanticus',
     'bolge': 'Karadeniz',
     'endemik': True,
     'grup': 'Balık',
     'iller': ['Bolu'],
     'iucn': 'VU',
     'kaynaklar': [('Çiçek, E., Sungur, S., Fricke, R., Seçer, B. (2023). Freshwater lampreys and fishes of Türkiye; an annotated checklist, 2023. '
                    'Turkish Journal of Zoology 47(6): 324–468. doi:10.55730/1300-0179.3147',
                    'https://journals.tubitak.gov.tr/zoology/vol47/iss6/2'),
                   ('Freyhof, J., Yoğurtçuoğlu, B., Jouladeh-Roudbar, A., Kaya, C. (2025). Handbook of Freshwater Fishes of West Asia. De Gruyter, '
                    "Berlin/Boston: 627 (Salmo abanticus, 'Abant trout')",
                    'https://publication.plazi.org/GgServer/html/C85F87D2FD2AFD6128ABFD54FCDFFC3A')],
     'no': 5,
     'tehdit': 'Abant Gölü mikro-havzasında ötrofikasyon ve kirlilik'},
    {'ad': 'Doğu Karadeniz Sıvacısı',
     'bil': 'Sitta krueperi',
     'bolge': 'Akdeniz',
     'endemik': False,
     'grup': 'Kuş',
     'iller': ['Antalya', 'Mersin', 'Niğde'],
     'iucn': 'LC',
     'kaynaklar': [("BirdLife International (2024/2025). Species factsheet: Krueper's Nuthatch Sitta krueperi. IUCN Red List geçmişi: 2016 ve 2024 Least "
                    'Concern.',
                    'https://datazone.birdlife.org/species/factsheet/kruepers-nuthatch-sitta-krueperi/details'),
                   ("Albayrak, T. & Erdoğan, A. (2005/2006). Breeding ecology of Krüper's Nuthatch (Sitta krueperi) near Antalya, Turkey. Israel Journal "
                    "of Zoology 51(4): 309–314; BirdLife IBA: Bolkar Mountains (Türkiye) — Krueper's Nuthatch LC, breeding, abundant",
                    'https://datazone.birdlife.org/site/factsheet/bolkar-mountains-iba-türkiye/details')],
     'no': 6,
     'tehdit': 'Yaşlı ibreli ormanlara bağımlı kuş türü'},
    {'ad': 'Çengel Boynuzlu Dağ Keçisi',
     'bil': 'Rupicapra rupicapra',
     'bolge': 'Karadeniz',
     'endemik': False,
     'grup': 'Memeli',
     'iller': ['Artvin', 'Rize'],
     'iucn': 'LC',
     'kaynaklar': [('Anderwald, P., Ambarlı, H., Avramov, S., Ciach, M., Corlatti, L., Farkas, A., Jovanović, M., Papaioannou, H., Peters, W., Sarasa, '
                    'M., Šprem, N., Weinberg, P., Willisch, C. (2021). Rupicapra rupicapra (amended version of 2020 assessment). The IUCN Red List of '
                    'Threatened Species 2021: e.T39255A195863093. doi:10.2305/IUCN.UK.2021-1.RLTS.T39255A195863093.en',
                    'https://www.wilddocu.de/?p=8835'),
                   ('Ambarlı, H. & Ambarlı, D. (2022). Has Endangered Anatolian Chamois a Future at Lesser Caucasus Alpine Grasslands? Asian Grassland '
                    'Conference, Ankara, 19–21 Nisan 2022, s. 17 (özet bildiri)',
                    'https://open.metu.edu.tr/handle/11511/106681'),
                   ("Wilddocu: Anatolian chamois (Rupicapra rupicapra asiatica) — Türkçe adlar: çengel boynuzlu dağ keçisi; H. Ambarlı'ya atfen "
                    "Türkiye'de 500–750 birey",
                    'https://www.wilddocu.de/anatolian-chamois-rupicapra-rupicapra-asiatica/'),
                   ('Wilson, D. E. & Mittermeier, R. A. (eds.) (2011). Handbook of the Mammals of the World, Vol. 2 — Rupicapra asiatica (Plazi işlemi): '
                    "'Classified as Least Concern on The IUCN Red List (as R. rupicapra asiatica and R. r. caucasica)'",
                    'https://tb.plazi.org/GgServer/html/03F5071399CBFF70037DF38DF882F95B')],
     'no': 7,
     'tehdit': 'Kaçak avcılık ve yüksek dağ habitat bölünmesi'},
    {'ad': 'Çatalca Peygamber Çiçeği',
     'bil': 'Centaurea hermannii',
     'bolge': 'Marmara',
     'endemik': True,
     'grup': 'Bitki',
     'iller': ['İstanbul'],
     'iucn': 'CR',
     'kaynaklar': [("Vikipedi: Centaurea hermannii — 'endemic plant of Turkey … found only in Çatalca Peninsula, and threatened by habitat loss'",
                    'https://en.wikipedia.org/wiki/Centaurea_hermannii')],
     'no': 8,
     'tehdit': 'İstanbul-Çatalca hattında kentsel genişleme ve otoyollar'},
    {'ad': 'Vagner Engereği',
     'bil': 'Montivipera wagneri',
     'bolge': 'Doğu Anadolu',
     'endemik': False,
     'grup': 'Sürüngen',
     'iller': ['Kars'],
     'iucn': 'CR',
     'kaynaklar': [('Mebert, K., Göçmen, B., Karış, M., İğci, N., Ursenbacher, S. (2016). The Valley of Four Viper Species and a Highland of Dwarfs: '
                    'Fieldwork on Threatened Vipers in Northeastern Turkey. Reptiles & Amphibians 23(1): 1–9.',
                    'https://journals.ku.edu/reptilesandamphibians/article/download/14084/12988')],
     'no': 9,
     'tehdit': 'Vadi tabanlarında taş ocakları ve yasa dışı toplama'},
    {'ad': 'Akdeniz Foku',
     'bil': 'Monachus monachus',
     'bolge': 'Akdeniz',
     'endemik': False,
     'grup': 'Memeli',
     'iller': ['Muğla', 'Antalya', 'Mersin'],
     'iucn': 'VU',
     'kaynaklar': [('Karamanlidis, A. A. (2024). Current status, biology, threats and conservation priorities of the Vulnerable Mediterranean monk seal. '
                    'Endangered Species Research 53: 341–361. doi:10.3354/esr01304',
                    'https://int-res.com/abstracts/esr/v53/p341-361'),
                   ("Marine Mammal Commission: Mediterranean monk seal — IUCN Haziran 2023'te türü Endangered'dan Vulnerable'a aldı",
                    'https://www.mmc.gov/priority-topics/species-of-concern/mediterranean-monk-seal'),
                   ('Akdeniz Koruma Vakfı: Mediterranean monk seal', 'https://akdenizkoruma.org.tr/en/our-work/marine-species/b/mediterranean-monk-seal'),
                   ('Gücü, A. C. & Ok, M. (2009). Occurrence of the critically endangered Mediterranean monk seal at Olympos-Beydağları National Park, '
                    'Turkey. Zoology in the Middle East 46(1): 3–8; Gücü & Ok, Cilician Basin çalışması (ODTÜ açık erişim)',
                    'https://open.metu.edu.tr/handle/11511/55655'),
                   ('IUCN Red List: Monachus monachus (e.T13653A238637039; Sea Shepherd haberindeki bağlantı)',
                    'https://www.iucnredlist.org/species/13653/238637039')],
     'no': 10,
     'tehdit': 'Kıyı mağaralarının kaybı, deniz kirliliği ve ağ kazaları'},
    {'ad': 'Kazdağı Göknarı',
     'bil': 'Abies nordmanniana subsp. equi-trojani',
     'bolge': 'Marmara',
     'endemik': True,
     'grup': 'Bitki',
     'iller': ['Çanakkale', 'Balıkesir', 'Bursa'],
     'iucn': 'EN',
     'kaynaklar': [('Usta, N. & Tavşanoğlu, Ç. (2023). Anadolu endemiği Kazdağı göknarı (Abies nordmanniana (Stev.) subsp. equi-trojani (Aschers. & '
                    'Sint. ex Boiss) Coode et Cullen): Bildiklerimiz ve araştırma gereksinimleri. Turkish Journal of Forestry 24(3): 329–345. '
                    'doi:10.18182/tjf.1293159',
                    'https://dergipark.org.tr/tr/pub/tjf/article/1293159'),
                   ('Knees, S. & Gardner, M. (2011). Abies nordmanniana subsp. equi-trojani. The IUCN Red List of Threatened Species 2011: '
                    'e.T31325A9626365. doi:10.2305/IUCN.UK.2011-2.RLTS.T31325A9626365.en',
                    'https://www.wikipedia.org/wiki/Trojan_fir'),
                   ("POWO (Kew): Abies nordmanniana subsp. equi-trojani (Asch. & Sint. ex Boiss.) Coode & Cullen — 'native range NW Türkiye'",
                    'https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:77084608-1')],
     'no': 11,
     'tehdit': 'Kazdağı relikt orman ekosistemi, yangın ve kuraklık'},
    {'ad': 'Karadeniz Muturu',
     'bil': 'Phocoena phocoena relicta',
     'bolge': 'Karadeniz',
     'endemik': False,
     'grup': 'Memeli',
     'iller': ['Samsun', 'Sinop', 'Zonguldak'],
     'iucn': 'EN',
     'kaynaklar': [('Tonay, A. M., Yazıcı, Ö., Dede, A., Bilgin, S., Danyer, E., Aytemiz, I., Maracı, Ö., Öztürk, A. A., Öztürk, B., Bilgin, R. (2016 '
                    'çevrimiçi; 2017, cilt 28(4)). Is there a distinct harbor porpoise subpopulation in the Marmara Sea? Mitochondrial DNA Part A 28(4): '
                    '558–564. doi:10.3109/24701394.2016.1155118',
                    'https://air.unimi.it/handle/2434/1195941'),
                   ('Popov, D. vd. (2023). Assessment of the bycatch level for the Black Sea harbour porpoise in the light of new data on population '
                    'abundance. Frontiers in Marine Science 10: 1119983. doi:10.3389/fmars.2023.1119983',
                    'https://frontiersin.org/journals/marine-science/articles/10.3389/fmars.2023.1119983/text'),
                   ('Birkun, A. Jr. & Frantzis, A. (2008). Phocoena phocoena ssp. relicta. The IUCN Red List of Threatened Species 2008: '
                    'e.T17030A6737111.',
                    'http://dx.doi.org/10.2305/IUCN.UK.2008.RLTS.T17030A6737111.en'),
                   ("Heredity (2019), s41437-019-0284-1: Black Sea harbour porpoise population genetics ('endangered' by IUCN; Karadeniz, Marmara, Kuzey "
                    'Ege)',
                    'https://www.nature.com/articles/s41437-019-0284-1')],
     'no': 12,
     'tehdit': 'Yoğun denizel trafik ve ağlara kazara yakalanma'},
    {'ad': 'İstanbul Kardeleni',
     'bil': 'Galanthus plicatus subsp. byzantinus',
     'bolge': 'Marmara',
     'endemik': True,
     'grup': 'Bitki',
     'iller': ['İstanbul'],
     'iucn': 'LC',
     'kaynaklar': [("TÜBİTAK Bilim Teknik (Temmuz 2025). Türkiye'nin endemik bitkileri posteri — 'İstanbul kardeleni – Galanthus plicatus subsp. "
                    "byzantinus'",
                    'https://bilimteknik.tubitak.gov.tr/sites/default/files/posterler/bilim_teknik_poster_turkiye_endemik_bitkiler_temmuz_2025.pdf'),
                   ('Tuncay, H. Ö. & Akalın Urusak, E. (2018). Endemism in Istanbul Plants. European Journal of Biology 77(1): 38–41',
                    'https://dergipark.org.tr/en/download/article-file/492422'),
                   ('Zubov, D., Konca, M., Davis, A. P. (2019). Galanthus bursanus (Amaryllidaceae), a new snowdrop species endemic to the Marmara Sea '
                    'region. Kew Bulletin (doi:10.1007/s12225-019-9806-5)',
                    'https://link.springer.com/article/10.1007/s12225-019-9806-5')],
     'no': 13,
     'tehdit': 'Ticarî soğan sökümü ve ormanlık alan tahribatı'},
    {'ad': 'Kara Akbaba',
     'bil': 'Aegypius monachus',
     'bolge': 'Marmara',
     'endemik': False,
     'grup': 'Kuş',
     'iller': ['Balıkesir', 'Bursa'],
     'iucn': 'NT',
     'kaynaklar': [('UNEP/CMS/RAPTORS/MOS3/Report/Annex VI/Rev.1 — Raptors MOU Action Plan, Category 1: küresel IUCN Kırmızı Liste durumları (2022) — '
                    'Aegypius monachus NT',
                    'https://www.cms.int/sites/default/files/document/Raptors_MOS3_report_Annex%206%20Action%20PlanRev1_EN_0.pdf'),
                   ('IUCN (2022). Mediterranean raptors red list regional assessment özeti (PDF: raptors-mediterranean-2022)',
                    'https://www.iucn.org/sites/default/files/2022-11/raptors-mediterranean-2022_compressed.pdf')],
     'no': 14,
     'tehdit': 'Zehirli et yemleme ve yaşlı çam ormanlarının kesimi'},
    {'ad': 'Beyşehir Kurbağası',
     'bil': 'Pelophylax caralitanus',
     'bolge': 'Akdeniz',
     'endemik': True,
     'grup': 'Amfibi',
     'iller': ['Konya', 'Isparta', 'Denizli', 'Burdur', 'Afyon'],
     'iucn': 'VU',
     'kaynaklar': [('Başkale, E., Sözbilen, D., Polat, F. (2017). Population ecology and distribution of Pelophylax caralitanus (Arikan, 1988), in the '
                    'Lakes district, southwestern Anatolia, Turkey (Anura: Ranidae). Herpetozoa 29(3/4): 143–153. Wien, 30 Ocak 2017.',
                    'https://www.zobodat.at/pdf/HER_29_3_4_0143-0153.pdf'),
                   ('IUCN SSC Amphibian Specialist Group (2023). Pelophylax caralitanus. The IUCN Red List of Threatened Species 2023: '
                    'e.T135806A176124496. doi:10.2305/IUCN.UK.2023-1.RLTS.T135806A176124496.en',
                    'https://en.wikipedia.org/wiki/Pelophylax_caralitanus'),
                   ('Sinsch, U., Werding, S., Kaya, U. (2023). Diversity of Water Frogs Pelophylax spp. in Turkey: Do Mating Vocalizations Mirror '
                    'Nominal Taxon Delimitation? Animals 13(11): 1725. doi:10.3390/ani13111725',
                    'https://pmc.ncbi.nlm.nih.gov/articles/PMC10251903'),
                   ('Şirin, A., Kıraç, A., Akyıldız, G. K., Başkale, E. (2024). Assessing population size and survival rate of Pelophylax bedriagae '
                    'caralitanus, in a well-protected Nature Park in Türkiye. Turkish Journal of Zoology (2024)',
                    'https://gcris.pau.edu.tr/bitstream/11499/57393/1/Assessing%20population%20size%20and%20survival%20rate%20of%20Pelophylax%20bedriag.pdf')],
     'no': 15,
     'tehdit': 'Göller Bölgesi/Marmara sulak alan kurutulması ve kirlilik'},
    {'ad': 'Anadolu Parsı',
     'bil': 'Panthera pardus tulliana',
     'bolge': 'Ege',
     'endemik': False,
     'grup': 'Memeli',
     'iller': ['Muğla', 'Antalya'],
     'iucn': 'EN',
     'kaynaklar': [('Vikipedi: Panthera pardus tulliana — IUCN EN; Türkiye, Kafkasya, Azerbaycan, Gürcistan, Ermenistan, Irak, İran, Türkmenistan, '
                    'Afganistan',
                    'https://en.wikipedia.org/wiki/Panthera_pardus_tulliana'),
                   ('Jacobson, A. P. vd. (2016). Leopard (Panthera pardus) status, distribution, and the research efforts across its range. PeerJ 4: '
                    'e1974. doi:10.7717/peerj.1974',
                    'https://pmc.ncbi.nlm.nih.gov/articles/PMC4861552'),
                   ('Ünal, Y. vd. (2023). New records of the living Anatolian leopard (Panthera pardus tulliana L., 1758) in the Mediterranean region of '
                    'Turkey. Applied Ecology and Environmental Research 21(2): 1043–1059',
                    'https://researchgate.net/profile/Mustafa-Ersin/publication/371390661_NEW_RECORDS_OF_THE_LIVING_ANATOLIAN_LEOPARD_PANTHERA_PARDUS_TULLIANA_L_1758_IN_THE_MEDITERRANEAN_REGION_OF_TURKEY/links/64cd606640a524707b97d659/NEW-RECORDS-OF-THE-LIVING-ANATOLIAN-LEOPARD-PANTHERA-PARDUS-TULLIANA-L-1758-IN-THE-MEDITERRANEAN-REGION-OF-TURKEY.pdf'),
                   ("Borner, M. 'Leopards in Western Turkey'. Oryx (Cambridge Core): P. p. tulliana GB Türkiye'de hayatta; doğu Türkiye'de saxicolor",
                    'https://cambridge.org/core/services/aop-cambridge-core/content/view/99D7952B135D9E2C66D817F90035BE6F/S0030605300014769a.pdf/leopards-in-western-turkey.pdf'),
                   ('Sarı, A., Gündoğdu, E., Başkaya, Ş., Arpacık, A. (2020). Habitat preference by the Anatolian leopard (Panthera pardus tulliana '
                    'Valenciennes, 1856) in Northeastern Anatolia, Türkiye. Belgian Journal of Zoology 150: 153–168. doi:10.26496/bjz.2020.78',
                    'https://informahealthcare.com/doi/ref/10.1080/24750263.2022.2105963?scroll=top')],
     'no': 16,
     'tehdit': 'Tepe yırtıcı; biyolojik koridor kopukluğu ve kaçak av'},
    {'ad': 'Likya Orkidesi',
     'bil': 'Ophrys lycia',
     'bolge': 'Akdeniz',
     'endemik': True,
     'grup': 'Bitki',
     'iller': ['Antalya'],
     'iucn': 'CR',
     'kaynaklar': [('T.C. Çevre, Şehircilik ve İklim Değişikliği Bakanlığı: Antalya İli, Kaş–Kekova Özel Çevre Koruma Bölgesi tanıtım broşürü (Ophrys '
                    "lycia — 'Kaş/Likya orkidesi')",
                    'https://webdosya.csb.gov.tr/db/tabiat/icerikler/kekova-20211124130122.pdf'),
                   ("Deniz, İ. G. Antalya'nın endemik ve tehlike altındaki Ophrys türleri (Acta Horticulturae, ISHS): 'Ophrys lycia and Ophrys climacis "
                    "are endemic to Antalya … under serious threat'",
                    'https://ishs.org/ishs-article/1002_3/'),
                   ('Habertürk (2025/2026 haberi): Nesli tehlike altındaki Likya orkidesi ilk kez tohumdan üretildi — Akdeniz Koruma Derneği & Ege '
                    'Üniversitesi projesi',
                    'https://www.haberturk.com/nesli-tehlike-altindaki-likya-orkidesi-ilk-kez-tohumdan-uretildi-3876296')],
     'no': 17,
     'tehdit': 'Salep amaçlı aşırı yumru toplama ve makilik tahribatı'},
    {'ad': 'Likya Semenderi',
     'bil': 'Lyciasalamandra billae',
     'bolge': 'Akdeniz',
     'endemik': True,
     'grup': 'Amfibi',
     'iller': ['Antalya'],
     'iucn': 'CR',
     'kaynaklar': [('Bülbül, U. & Özkan, H. (2021). New locality record of the critically endangered and endemic species, Lyciasalamandra billae '
                    '(Franzen & Klewen, 1987) (Amphibia: Salamandridae) from Turkey. Turkish Journal of Bioscience and Collections 5(2): 141–145.',
                    'https://dergipark.org.tr/en/download/article-file/1813538'),
                   ('IUCN: Lyciasalamandra billae ssp. billae (2017) e.T61915A112693602; tür düzeyi 2023 değerlendirmesi e.T112693185A112694368 (IUCN '
                    'SSC Amphibian Specialist Group) — Vikipedi atıfları',
                    'https://en.wikipedia.org/wiki/Lyciasalamandra_billae'),
                   ('Amphibian Species of the World (AMNH): Lyciasalamandra billae',
                    'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Salamandridae/Salamandrinae/Lyciasalamandra/Lyciasalamandra-billae')],
     'no': 18,
     'tehdit': 'Karstik dar habitat, orman yangınları ve turizm'},
    {'ad': 'Milas Lalesi',
     'bil': 'Tulipa cinnabarina subsp. toprakii',
     'bolge': 'Ege',
     'endemik': True,
     'grup': 'Bitki',
     'iller': ['Muğla'],
     'iucn': 'CR',
     'kaynaklar': [('Eker, İ., Yıldırım, H., Altıoğlu, Y. (2016). Tulipa cinnabarina subsp. toprakii (Liliaceae), a new subspecies from southwestern '
                    'Anatolia. PhytoKeys 69: 65–70. doi:10.3897/phytokeys.69.9302',
                    'https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5029141/'),
                   ("POWO (Kew): Tulipa cinnabarina subsp. toprakii Yıldırım & Eker — kabul edilen alt tür; 'native range SW Türkiye'",
                    'https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:60472945-2'),
                   ('Plazi: Tulipa cinnabarina K.Perss. subsp. toprakii Yildirim & Eker, 2016 (PhytoKeys 69: 66–70)',
                    'https://tb.plazi.org/GgServer/html/6DB3033EC32F5E5D938E12F51A183D06')],
     'no': 19,
     'tehdit': 'Tarla/zeytinlik açma ve kontrolsüz soğan toplama'},
    {'ad': 'Sığla Ağacı',
     'bil': 'Liquidambar orientalis',
     'bolge': 'Ege',
     'endemik': False,
     'grup': 'Bitki',
     'iller': ['Muğla', 'Aydın', 'Antalya', 'Isparta', 'Burdur'],
     'iucn': 'EN',
     'kaynaklar': [('Vikipedi: Liquidambar orientalis — Conservation status: Endangered (IUCN 3.1); Muğla (Köyceğiz–Dalyan) ve Rodos adası',
                    'https://en.wikipedia.org/wiki/Liquidambar_orientalis'),
                   ('Turkish Journal of Botany 47(5), Article 5 (2023): iklim değişikliği ve Liquidambar orientalis dağılımı. '
                    'doi:10.55730/1300-008X.2774',
                    'https://journals.tubitak.gov.tr/botany/vol47/iss5/5'),
                   ('Akbaş, K. (Muğla Sıtkı Koçman Üniversitesi): Liquidambar orientalis Mill. ormanlarının floristik çeşitliliği (DergiPark)',
                    'https://dergipark.org.tr/en/download/article-file/1182988')],
     'no': 20,
     'tehdit': 'Taşkın taban suyu çekilmesi ve tarımsal drenaj'},
    {'ad': 'Alageyik',
     'bil': 'Dama dama',
     'bolge': 'Akdeniz',
     'endemik': False,
     'grup': 'Memeli',
     'iller': ['Antalya'],
     'iucn': 'LC',
     'kaynaklar': [('Ünal, Y., Şentürk, Ö., Kavgacı, A., Süel, H., Gülsoy, S., Oğurlu, İ. (2022). Modeling habitat suitability and utilization of the '
                    'last surviving populations of fallow deer (Dama dama Linnaeus, 1758). Journal of Forestry Research 33(2): 721–730. '
                    'doi:10.1007/s11676-021-01391-z',
                    'https://link.springer.com/content/pdf/10.1007/s11676-021-01391-z.pdf'),
                   ('Masseti, M. & Mertzanidou, D. (2008). Dama dama. The IUCN Red List of Threatened Species 2008: e.T42188A10656554. '
                    'doi:10.2305/IUCN.UK.2008.RLTS.T42188A10656554.en',
                    'https://link.springer.com/article/10.1007/s11676-021-01391-z'),
                   ('Arslangündoğdu, Z., Kasparek, M., Sarıbaşak, H., Kaçar, M. S., Yöntem, O., Şahin, M. T. (2010). Development of the population of '
                    'the European fallow deer, Dama dama dama (Linnaeus, 1758), in Turkey. Zoology in the Middle East 49(1): 3–12',
                    'https://link.springer.com/article/10.1007/s11676-021-01391-z')],
     'no': 21,
     'tehdit': 'Genetik darboğaz, kaçak avlanma ve alan daralması'},
    {'ad': 'Datça Hurması',
     'bil': 'Phoenix theophrasti',
     'bolge': 'Ege',
     'endemik': False,
     'grup': 'Bitki',
     'iller': ['Muğla', 'Antalya'],
     'iucn': 'NT',
     'kaynaklar': [('Médail, F. vd. (2019). What is a tree in the Mediterranean Basin hotspot? A critical analysis. Forest Ecosystems 6: 19, Tablo 3. '
                    'doi:10.1186/s40663-019-0170-6',
                    'https://forestecosyst.springeropen.com/articles/10.1186/s40663-019-0170-6/tables/3'),
                   ('WWF Terrestrial Ecoregions: Southeastern Europe — Aegean and Western Turkey sclerophyllous and mixed forests (PA1201) açıklaması',
                    'https://ecoregions.worldwildlife.org/ecoregions/pa1201')],
     'no': 22,
     'tehdit': 'Kıyı kanyonlarında sınırlı yayılış ve yangın riski'},
    {'ad': 'Büyük Menderes Yılanı',
     'bil': 'Zamenis hohenackeri (syn. Elaphe hohenackeri)',
     'bolge': 'Doğu Anadolu',
     'endemik': False,
     'grup': 'Sürüngen',
     'iller': ['Ağrı', 'Muğla'],
     'iucn': 'LC',
     'kaynaklar': [('Mulder, J. (2019). Annotated checklist of the herpetofauna (Amphibia, Reptilia) of Mount Ararat and surroundings. Amphibian & '
                    'Reptile Conservation 13(1) [General Section]: 162–172 (e175).',
                    'https://archive.org/download/biostor-286407/biostor-286407.pdf'),
                   ('EUNIS (EEA): Zamenis hohenackeri — IUCN Red List World: Least Concern', 'https://eunis.eea.europa.eu/species/316302'),
                   ('Vikipedi: Transcaucasian ratsnake (Z. hohenackeri) — Ermenistan, Azerbaycan, Gürcistan, İran, Irak, İsrail, Lübnan, Rusya, Suriye, '
                    'Türkiye; alt tür Z. h. lyciensis Hofmann vd. 2018 (GB Türkiye)',
                    'https://en.wikipedia.org/wiki/Transcaucasian_ratsnake')],
     'no': 23,
     'tehdit': 'Vadi habitatı parçalanması ve insan baskısı'},
    {'ad': 'Anadolu Engereği',
     'bil': 'Vipera anatolica',
     'bolge': 'Akdeniz',
     'endemik': True,
     'grup': 'Sürüngen',
     'iller': ['Antalya'],
     'iucn': 'CR',
     'kaynaklar': [('Zinenko, O., Avcı, A., Spitzenberger, F., Tupikov, A., Shiryaev, K., Bozkurt, E., Ilgaz, Ç., Stümpel, N. (2016). Rediscovered and '
                    'critically endangered: Vipera anatolica Eiselt & Baran, 1970, of the western Taurus Mountains (Turkey), with remarks on its '
                    'ecology. Herpetozoa 28(3/4): 141–148.',
                    'https://www.zobodat.at/pdf/HER_28_3_4_0141-0148.pdf'),
                   ('Göçmen, B., Mebert, K., Karış, M., Oğuz, M. A., Ursenbacher, S. (2017). A new population and subspecies of the critically '
                    'endangered Anatolian meadow viper Vipera anatolica in eastern Antalya province. Amphibia-Reptilia 38(3): 289–305.',
                    'https://edoc.unibas.ch/60825'),
                   ('Reptile Database: Vipera anatolica Eiselt & Baran, 1970 — IUCN Red List: Critically Endangered (CR); alt türler V. a. anatolica ve '
                    'V. a. senliki',
                    'https://reptile-database.reptarium.cz/Vipera/anatolica')],
     'no': 24,
     'tehdit': 'Çok dar karstik yayılış (Kohu Dağı), aşırı otlatma ve kaçakçılık'},
    {'ad': 'Toros Kurbağası',
     'bil': 'Rana holtzi',
     'bolge': 'Akdeniz',
     'endemik': True,
     'grup': 'Amfibi',
     'iller': ['Niğde', 'Mersin'],
     'iucn': 'CR',
     'kaynaklar': [('Başkale, E., Çevik, İ. E., Kaya, U., Kumlutaş, Y., Olgun, K. New data on the distribution of the Taurus Frog Rana holtzi Werner, '
                    '1898, in the Bolkar Mountains of Turkey (Anura: Ranidae). Herpetozoa 24(3/4): 113–120.',
                    'https://www.zobodat.at/pdf/HER_24_3_4_0113-0120.pdf'),
                   ('Baran, İ., Ilgaz, Ç., Kumlutaş, Y., Olgun, K., Avcı, A., İret, F. (2007). On New Populations of Rana holtzi and Rana macrocnemis '
                    '(Ranidae: Anura). Turkish Journal of Zoology 31(3): 241–247.',
                    'https://journals.tubitak.gov.tr/zoology/vol31/iss3/7'),
                   ("Anadolu Ajansı / Daily Sabah: Global warming threatens Türkiye's critically endangered Taurus frog (uzman: M. Karış, Nevşehir Hacı "
                    'Bektaş Veli Üniversitesi) — IUCN Kırmızı Liste: CR',
                    'https://aa.com.tr/en/environment/global-warming-threatens-turkiyes-critically-endangered-taurus-frog-expert/2733828'),
                   ("Vikipedi: Rana holtzi — 'endemic to Turkey'; tür R. macrocnemis'in alt türü/ sinonimi olabilir (IUCN 3.1: CR)",
                    'https://en.wikipedia.org/wiki/Rana_holtzi')],
     'no': 25,
     'tehdit': 'Bolkar buzul göllerine istilacı balık salınımı ve turizm'},
    {'ad': 'Anadolu Dikenli Faresi',
     'bil': 'Acomys cilicicus',
     'bolge': 'Akdeniz',
     'endemik': True,
     'grup': 'Memeli',
     'iller': ['Mersin'],
     'iucn': 'DD',
     'kaynaklar': [('Çetintaş, O., Matur, F., Sözen, M. (2017). Distribution and conservation of Acomys cilicicus (Mammalia: Rodentia) in Turkey. '
                    'Turkish Journal of Zoology 41(6): 1059–1068. doi:10.3906/zoo-1606-57',
                    'https://journals.tubitak.gov.tr/zoology/vol41/iss6/11'),
                   ('Gerrie, R. & Kennerley, R. (2019). Acomys cilicicus. IUCN Red List 2019: e.T264A22453458; Vikipedi: Asia Minor spiny mouse',
                    'https://en.wikipedia.com/wiki/Acomys_cilicicus'),
                   ('Matur, F., Çetintaş, O., Irmak, S., Çolak, F., Ekmen, H., Mustafaoğlu, G., Sözen, M. Assessing the Taxonomic Status and '
                    'Evolutionary History of Acomys cilicicus: Insights from mtDNA Analysis (Balıkesir Üniv. açık erişim)',
                    'https://acikerisim.balikesir.edu.tr/bitstreams/7904580d-5680-4459-ac6b-b396b3190f9f/download'),
                   ("'Türkiye dikenli faresi Acomys cilicicus'un yayılış alanının belirlenmesi' (YÖK Açık Bilim kaydı)",
                    'https://acikbilim.yok.gov.tr/handle/20.500.12812/596994')],
     'no': 26,
     'tehdit': 'Çukurova sahil bandında yapılaşma ve tarım açma'},
    {'ad': 'Sultan Sazlığı Dişli Sazancığı',
     'bil': 'Aphanius danfordii',
     'bolge': 'İç Anadolu',
     'endemik': True,
     'grup': 'Balık',
     'iller': ['Kayseri'],
     'iucn': 'CR',
     'kaynaklar': [('Vikipedi: Anatolichthys (Aphanius) danfordii — IUCN CR (Freyhof 2014, IUCN Red List 2014: e.T19483002A19848296); Kızılırmak ve '
                    'yukarı Seyhan havzalarına endemik; Sultan Sazlığı',
                    'https://en.wikipedia.org/wiki/Anatolichthys_danfordii'),
                   ('DergiPark makalesi: Sultan Sazlığı Balık Faunası ve Seyhan Havzasından Giriş Yapan Balık Türlerinin Çeşitlilik ve Korunma Üzerine '
                    'Olası Etkileri (A. danfordii endemik türler arasında)',
                    'https://dergipark.org.tr/en/download/article-file/1367089'),
                   ('Life-history traits of Aphanius danfordii (Boulenger, 1890), endemic to Kızılırmak Basin (Turkey). Journal of Applied Ichthyology '
                    '(2012), doi:10.1111/jai.12036',
                    'http://onlinelibrary.wiley.com/doi/10.1111/jai.12036/abstract')],
     'no': 27,
     'tehdit': 'Kıyı lagünlerinde kuraklık, aşırı tuzlanma ve kirlilik'},
    {'ad': 'Caretta Caretta',
     'bil': 'Caretta caretta',
     'bolge': 'Akdeniz',
     'endemik': False,
     'grup': 'Sürüngen',
     'iller': ['Antalya', 'Muğla', 'Mersin', 'Adana', 'Hatay'],
     'iucn': 'LC',
     'kaynaklar': [('Aidek, A. E., Saad, A., Jablonski, D., Esterbauer, H., Fritz, U. (2024). Turtles and tortoises of Syria: Diversity, distribution, '
                    'and conservation. Zootaxa 5506(2): 151–193 (Caretta caretta, s. 158)',
                    'https://tb.plazi.org/GgServer/html/03B9F52AC722FF8304B62DBDF108F875'),
                   ('Casale, P. & Tucker, A. D. (2017). Caretta caretta (amended version of 2015 assessment). IUCN Red List of Threatened Species; '
                    'Casale, P. vd. (2018). Mediterranean sea turtles: current knowledge and priorities for conservation and research. Endangered '
                    'Species Research 36: 229–267. doi:10.3354/esr00901',
                    'https://arpi.unipi.it/retrieve/e0d6c92e-82d8-fcf8-e053-d805fe0aa794/Casale%20et%20al%202018_MedRev%2bSuppl.pdf'),
                   ('IUCN Marine Turtle Specialist Group açıklaması (aktaran Archelon, 11.01.2016): New IUCN Red List Assessment of the Loggerhead Sea '
                    'Turtle in the Mediterranean',
                    'https://archelon.gr/en/news/new-iucn-red-list-assessment-of-the-loggerhead-sea-turtle-caretta-caretta-in-the-mediterranean-long-term-protection-pays-off')],
     'no': 28,
     'tehdit': 'Yuvalama kumsallarında insan kullanımı ve yapay ışık'},
    {'ad': 'Silifke Kekiği',
     'bil': 'Origanum minutiflorum',
     'bolge': 'Akdeniz',
     'endemik': True,
     'grup': 'Bitki',
     'iller': ['Isparta', 'Antalya'],
     'iucn': 'EN',
     'kaynaklar': [('Yıldız, G., Temel, H. E., Kırımer, N. — 5-Lipoxygenase enzyme inhibitory activity of Origanum minutiflorum O. Schwarz et P.H. Davis '
                    'various extracts (Van YYÜ AVESİS bildiri özeti)',
                    'https://avesis.yyu.edu.tr/publication/details/ec058115-3271-44a1-93b4-0963ce25015c/oai'),
                   ('Süleyman Demirel Üniversitesi Fen Bilimleri Enstitüsü Dergisi — Göller Yöresi endemik bitkileri (doi:10.19113/sdufenbed.435174): '
                    "'Local endemics that have economic importance in the region are Origanum minutiflorum…'",
                    'https://dx.doi.org/10.19113/sdufenbed.435174'),
                   ('Özçelik, H. Flora of Dedegül Mountain and Its Effects to Agricultural Production of Lakes Region (S. Demirel Üniv. Fen-Edebiyat '
                    'Fak., Isparta; DergiPark) — Origanum minutiflorum ticari kekik olarak anılır',
                    'https://dergipark.org.tr/en/download/article-file/608991')],
     'no': 29,
     'tehdit': 'Ticari aşırı toplama ve taş ocakları tahribatı'},
    {'ad': 'Küçük Akbaba',
     'bil': 'Neophron percnopterus',
     'bolge': 'Akdeniz',
     'endemik': False,
     'grup': 'Kuş',
     'iller': ['Hatay', 'Kahramanmaraş'],
     'iucn': 'EN',
     'kaynaklar': [('UNEP/CMS/RAPTORS/MOS3/Report/Annex VI/Rev.1 — Raptors MOU Action Plan, Category 1: küresel IUCN Kırmızı Liste durumları (2022) — '
                    'Neophron percnopterus EN (2015 yürürlük tarihli Annex 3 listesinde de EN)',
                    'https://www.cms.int/sites/default/files/document/Raptors_MOS3_report_Annex%206%20Action%20PlanRev1_EN_0.pdf')],
     'no': 30,
     'tehdit': 'Zehirli karkaslar ve enerji hatlarına çarpma'},
    {'ad': 'Bozkır Kartalı',
     'bil': 'Aquila nipalensis',
     'bolge': 'Akdeniz',
     'endemik': False,
     'grup': 'Kuş',
     'iller': ['Hatay'],
     'iucn': 'EN',
     'kaynaklar': [('UNEP/CMS/RAPTORS/MOS3/Report/Annex VI/Rev.1 — Raptors MOU Action Plan, Category 1: küresel IUCN Kırmızı Liste durumları (2022) — '
                    'Aquila nipalensis EN',
                    'https://www.cms.int/sites/default/files/document/Raptors_MOS3_report_Annex%206%20Action%20PlanRev1_EN_0.pdf')],
     'no': 31,
     'tehdit': 'Açık mera dönüşümü ve enerji nakil hatları'},
    {'ad': 'Hatay Semenderi',
     'bil': 'Salamandra infraimmaculata',
     'bolge': 'Akdeniz',
     'endemik': False,
     'grup': 'Amfibi',
     'iller': ['Hatay', 'Adana', 'Mersin', 'Malatya', 'Bitlis', 'Erzincan', 'Konya'],
     'iucn': 'NT',
     'kaynaklar': [('Candan, K. (2022). Distribution range expansion of Salamandra infraimmaculata Martens, 1885 (Caudata: Salamandridae) in Anatolia, '
                    'Turkey, with a new locality record. Amphibian & Reptile Conservation 16(1) [General Section]: 136–147 (e307). Yayın: 15 Mart 2022.',
                    'https://amphibian-reptile-conservation.org/pdfs/Volume/Vol_16_no_1/ARC_16_1_%5BGeneral_Section%5D_136-147_e307.pdf'),
                   ('Kurnaz, M. (2022). Predicted current and future distribution of the fire salamander, Salamandra infraimmaculata in Turkey. Journal '
                    'of Wildlife and Biodiversity 6(4): 82–96. doi:10.5281/zenodo.7067459',
                    'https://zenodo.org/records/7067459/files/82-96%20Muamer%20research%20articlde.pdf'),
                   ('Özkan, H. & Bülbül, U. (2024). Northernmost Locality Record of the Near Eastern Fire Salamander, Salamandra infraimmaculata '
                    '(Martens, 1885) in Türkiye. Cumhuriyet Science Journal 45(2): 210–215. doi:10.17776/csj.1348667 (kaynakçada IUCN SSC ASG 2023, '
                    'e.T59466A175607822)',
                    'https://dergipark.org.tr/en/pub/csj/article/1348667'),
                   ('Amphibian Species of the World (AMNH): Salamandra infraimmaculata Martens, 1885',
                    'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Salamandridae/Salamandrinae/Salamandra/Salamandra-infraimmaculata')],
     'no': 32,
     'tehdit': 'Nemli vadi tabanlarının kuruması ve kirlilik'},
    {'ad': 'Yanardöner Çiçeği',
     'bil': 'Centaurea tchihatcheffii',
     'bolge': 'İç Anadolu',
     'endemik': True,
     'grup': 'Bitki',
     'iller': ['Ankara'],
     'iucn': 'CR',
     'kaynaklar': [('Çakaroğulları, D. (2005). The population biology of a narrow endemic, Centaurea tchihatcheffii Fisch. & Mey. (Compositae), in '
                    'Ankara, Turkey. ODTÜ Fen Bilimleri Enstitüsü yüksek lisans tezi, Eylül 2005, 89 s. (danışman: C. C. Bilgin)',
                    'https://open.metu.edu.tr/bitstream/handle/11511/15542/index.pdf'),
                   ('Ergüner Baytok, Y. (2008). Population status, threats and conservation approaches for a highly threatened endemic plant, Centaurea '
                    'tchihatcheffii Fisch. & Mey. ODTÜ doktora tezi (danışman: C. C. Bilgin)',
                    'https://open.metu.edu.tr/handle/11511/20202'),
                   ('Türk Farmasötik Bilimler Dergisi (Turkish Journal of Pharmaceutical Sciences) 10(2): 313–318 (2013) — Farklı renkteki Centaurea '
                    'tchihatcheffii çiçek uçucu yağları',
                    'https://turkjps.org/pdf/68f48462-babf-415b-b878-1e392d1c83af/articles/12398/313-318.pdf'),
                   ('Vikipedi: Centaurea tchihatcheffii', 'https://Www.wikipedia.org/wiki/Centaurea_tchihatcheffii')],
     'no': 33,
     'tehdit': 'Ankara Gölbaşı havzasında konutlaşma ve herbisitler'},
    {'ad': 'Eber Sarısı',
     'bil': 'Vuralia turcica (syn. Thermopsis turcica)',
     'bolge': 'Ege',
     'endemik': True,
     'grup': 'Bitki',
     'iller': ['Afyon'],
     'iucn': 'CR',
     'kaynaklar': [('Yıldız, M., Pehlivan, E., Terzi, H. (2017). Proteomic analysis of flowers at two developmental stages in Thermopsis turcica '
                    '(Fabaceae). Turkish Journal of Botany 41: 234–243. doi:10.3906/bot-1608-10',
                    'https://aj.tubitak.gov.tr/botany/issues/bot-17-41-3/bot-41-3-2-1608-10.pdf'),
                   ("Cenkci ve ark. (2012). Afyonkarahisar Endemiği Bir Bitki Türü: Thermopsis turcica'nın Dünü, Bugünü ve Ekonomiye Kazandırılması. AKÜ "
                    'Fen Bilimleri Dergisi (AKÜ FEBİD) 12: 021002',
                    'https://dergipark.org.tr/download/article-file/18408'),
                   ("Afyon Kocatepe Üniversitesi, Fen ve Mühendislik Bilimleri Dergisi 15: Endemik Thermopsis turcica'nın Morfolojik, Anatomik ve "
                    'Karyolojik Özellikleri (Temel ve ark.; kurum deposu kaydı)',
                    'http://hdl.handle.net/11630/4118'),
                   ('Uysal, T., Ertuğrul, K., Bozkurt, M. (2014). A new genus segregated from Thermopsis (Fabaceae: Papilionoideae): Vuralia. Plant '
                    'Systematics and Evolution 300(7): 1627–1637. doi:10.1007/s00606-014-0988-x',
                    'https://en.wikipedia.org/wiki/Vuralia')],
     'no': 34,
     'tehdit': 'Eber-Akşehir gölleri kuraklığı; bataklık drenajı'},
    {'ad': 'Pisidia Çan Çiçeği',
     'bil': 'Campanula iconia',
     'bolge': 'İç Anadolu',
     'endemik': False,
     'grup': 'Bitki',
     'iller': ['Konya'],
     'iucn': 'CR',
     'kaynaklar': [],
     'no': 35,
     'tehdit': 'Taş ocakları ve yol genişletme çalışmaları'},
    {'ad': 'Tuz Gölü Fare Otu',
     'bil': 'Nonea persica',
     'bolge': 'İç Anadolu',
     'endemik': False,
     'grup': 'Bitki',
     'iller': ['Konya', 'Aksaray'],
     'iucn': 'CR',
     'kaynaklar': [],
     'no': 36,
     'tehdit': 'Tuzcul bozkırların sürülmesi ve yeraltı suyu çöküşü'},
    {'ad': 'Konya Dişli Sazancığı',
     'bil': 'Aphanius iconii',
     'bolge': 'Akdeniz',
     'endemik': True,
     'grup': 'Balık',
     'iller': ['Isparta', 'Konya', 'Antalya'],
     'iucn': 'NE',
     'kaynaklar': [('Freyhof, J., Özuluğ, M., Saç, G. (2017). Neotype designation of Aphanius iconii, first reviser action to stabilise the usage of A. '
                    'fontinalis and A. meridionalis and comments on the family group names of fishes placed in Cyprinodontidae (Teleostei: '
                    'Cyprinodontiformes). Zootaxa 4294(5): 573–585. doi:10.11646/zootaxa.4294.5.6',
                    'https://www.mapress.com/zt/article/view/zootaxa.4294.5.6'),
                   ('FishBase: Anatolichthys (Aphanius) iconii — IUCN Red List Status: Not Evaluated',
                    'https://fishbase.mnhn.fr/summary/Aphanius-iconii.html'),
                   ('Freyhof, J., Yoğurtçuoğlu, B., Jouladeh-Roudbar, A., Kaya, C. (2025). Handbook of Freshwater Fishes of West Asia. De Gruyter, '
                    "Berlin/Boston: 705–706 (Anatolichthys iconii; 'Eğirdir killifish'). doi:10.1515/9783111677811",
                    'https://tb.plazi.org/GgServer/html/C85F87D2FD64FD2E2B39FF5EFEC1FD3E'),
                   ("Eschmeyer's Catalog of Fishes: Aphanius iconii Akşiray 1948 = geçerli Anatolichthys iconii; dağılım: Eğirdir ve Kovada gölleri, "
                    'Isparta',
                    'https://researcharchive.calacademy.org/research/ichthyology/catalog/fishcatget.asp?spid=39032')],
     'no': 37,
     'tehdit': 'Kapalı havza göl/kaynak sularının kuruması ve drenaj'},
    {'ad': 'Anadolu Yabani Koyunu',
     'bil': 'Ovis gmelinii anatolica',
     'bolge': 'İç Anadolu',
     'endemik': True,
     'grup': 'Memeli',
     'iller': ['Konya'],
     'iucn': 'EN',
     'kaynaklar': [('Atağ, G., Kaptan, D., Yüncü, E., Vural, K. B., Mereu, P., Pirastru, M. vd., Somel, M. (2024). Population genomic history of the '
                    'endangered Anatolian and Cyprian mouflons in relation to worldwide wild, feral, and domestic sheep lineages. Genome Biology and '
                    'Evolution 16(5): evae090 (PMC11109821)',
                    'https://pmc.ncbi.nlm.nih.gov/articles/PMC11109821/'),
                   ('Michel, S. & Ghoddousi, A. (2020). Ovis gmelini (Mouflon). The IUCN Red List of Threatened Species (Galemys 38 (2026), Michel '
                    "makalesinde atıf: 'Anatolian mouflon … Endangered (Michel & Ghoddousi 2020a)')",
                    'https://secem.es/sites/default/files/galemys/articles/Galemys-38-2026-F1-%20Michel.pdf'),
                   ('Özdirek, L. (2009). Estimation of demography and seasonal habitat use patterns of Anatolian mouflon (Ovis gmelinii anatolica) '
                    'population in Konya Bozdağ Protection Area using distance sampling. ODTÜ yüksek lisans tezi (danışman: A. Kence)',
                    'https://open.metu.edu.tr/bitstream/handle/11511/18923/index.pdf'),
                   ("Vikipedi: Mouflon (O. g. anatolica: çekirdek populasyon Konya; Ankara, Eskişehir vb.'ne yeniden salındı)",
                    'https://en.wikipedia.org/wiki/Mouflon')],
     'no': 38,
     'tehdit': 'Bozdağ üretme sahasında genetik darboğaz ve çit baskısı'},
    {'ad': 'Ankara Çiğdemi',
     'bil': 'Crocus ancyrensis',
     'bolge': 'İç Anadolu',
     'endemik': True,
     'grup': 'Bitki',
     'iller': ['Ankara'],
     'iucn': 'VU',
     'kaynaklar': [('IUCN SSC Turkey Plant Red List Authority (2020). 2020 Report (H. Duman, Ö. Balkız, A. E. Yaprak, koordinatörler): fotoğraf başlığı '
                    "'Crocus ancyrensis, endemic to Central Anatolia'",
                    'https://www.iucn.org/sites/default/files/2023-12/2020-turkey-plant-rla-report_publication.pdf'),
                   ("TÜBİTAK Bilim Teknik (Temmuz 2025). Türkiye'nin endemik bitkileri posteri — 'Ankara çiğdemi – Crocus ancyrensis'",
                    'https://bilimteknik.tubitak.gov.tr/sites/default/files/posterler/bilim_teknik_poster_turkiye_endemik_bitkiler_temmuz_2025.pdf'),
                   ("Vikipedi: Crocus ancyrensis; POWO/Species Wikimedia (tip yeri 'wild near Angora')",
                    'https://en.wikipedia.org/wiki/Crocus_ancyrensis')],
     'no': 39,
     'tehdit': 'Kentsel yerleşim ve doğal mera dönüşümü'},
    {'ad': 'Anadolu Benekli Semenderi',
     'bil': 'Neurergus strauchii',
     'bolge': 'Doğu Anadolu',
     'endemik': True,
     'grup': 'Amfibi',
     'iller': ['Elazığ', 'Malatya', 'Bingöl', 'Bitlis', 'Van', 'Siirt', 'Batman', 'Diyarbakır', 'Adıyaman'],
     'iucn': 'VU',
     'kaynaklar': [('Yıldız, M. Z., Bozkurt, M. A., Akman, B., Özcan, A. F., Çiçek, K., Sami, E. vd. (2018). Some new records of Anatolia Newt, '
                    "Neurergus strauchii (Steindachner 1887) from Eastern Anatolia, Turkey [Türkçe başlık: Türkiye'deki Anadolu Benekli Semenderi, "
                    "Neurergus strauchii, için Güneydoğu Anadolu'dan yeni kayıtlar]. Biological Diversity and Conservation 11(1): 120–124.",
                    'https://dergipark.org.tr/en/pub/biodicon/article/761846'),
                   ('Papenfuss, T., Sparreboom, M., Tok, V. vd. (2009). Neurergus strauchii. The IUCN Red List of Threatened Species 2009: '
                    'e.T14735A4458797. doi:10.2305/IUCN.UK.2009.RLTS.T14735A4458797.en',
                    'https://en.wikipedia.org/wiki/Neurergus_strauchii'),
                   ('Olgun, K., Avcı, A., Bozkurt, E., Üzüm, N., Olgun, H., Ilgaz, Ç. (2016). A new subspecies of Anatolia newt, Neurergus strauchii '
                    '(Steindachner, 1887) (Urodela: Salamandridae), from Tunceli, Eastern Turkey; Herpetologica 65(3) (2009) — N. s. strauchii ve N. s. '
                    'barani genetik karşılaştırması',
                    'https://bioone.org/journals/herpetologica/volume-65/issue-3')],
     'no': 40,
     'tehdit': 'Temiz pınarların borulara alınması ve kuraklık'},
    {'ad': 'Toy',
     'bil': 'Otis tarda',
     'bolge': 'İç Anadolu',
     'endemik': False,
     'grup': 'Kuş',
     'iller': ['Konya', 'Aksaray'],
     'iucn': 'EN',
     'kaynaklar': [('BirdLife International (2024). Species factsheet: Great Bustard Otis tarda. IUCN Red List geçmişi: 2023 Endangered, A3cd+4cd.',
                    'https://datazone.birdlife.org/species/factsheet/great-bustard-otis-tarda/details'),
                   ('BirdLife International (2023). Otis tarda Linnaeus, 1758. The IUCN Red List of Threatened Species 2023: '
                    'doi:10.2305/IUCN.UK.2023-1.RLTS.T22691900A226280431.en (GBIF threatStatus kaydı: ENDANGERED)',
                    'https://api.gbif.org/v1/species/176610773/distributions'),
                   ('Karakaş, R. & Akarsu, F. (2009). Recent status and distribution of the Great Bustard, Otis tarda, in Turkey. Zoology in the Middle '
                    'East 48: 25–34',
                    'https://datazone.birdlife.org/species/factsheet/great-bustard-otis-tarda/refs'),
                   ("Cambridge Core makalesi: Türkiye'de ürüyen Great Bustard popülasyonlarının Kırmızı Liste değerlendirmesi",
                    'https://www.cambridge.org/core/product/0963D1A3655A1417BB929B1F9F1F6842/core-reader')],
     'no': 41,
     'tehdit': 'Geniş bozkır habitat parçalanması ve tarımsal biçerdöverler'},
    {'ad': 'Ağrı Dağı Sümbülü',
     'bil': 'Bellevalia chionophila',
     'bolge': 'Doğu Anadolu',
     'endemik': False,
     'grup': 'Bitki',
     'iller': ['Ağrı'],
     'iucn': 'CR',
     'kaynaklar': [],
     'no': 42,
     'tehdit': 'Volkanik taşlık zeminlerde aşırı otlatma ve erozyon'},
    {'ad': 'Van Gölü İnci Kefali',
     'bil': 'Alburnus tarichi',
     'bolge': 'Doğu Anadolu',
     'endemik': True,
     'grup': 'Balık',
     'iller': ['Van', 'Bitlis'],
     'iucn': 'NT',
     'kaynaklar': [('Genetic diversity and population structure of Tarek (Alburnus tarichi), an endemic species to the Lake Van basin, Turkey. Aquatic '
                    'Living Resources (EDP Sciences, 2021). doi:10.1051/alr/2021005',
                    'https://www.alr-journal.org/10.1051/alr/2021005'),
                   ('Freyhof, J. (2014). Alburnus tarichi. The IUCN Red List of Threatened Species: e.T4375A19222678. '
                    'doi:10.2305/IUCN.UK.2014-1.RLTS.T4375A19222678.en',
                    'https://doi.org/10.2305/IUCN.UK.2014-1.RLTS.T4375A19222678.en')],
     'no': 43,
     'tehdit': 'Üreme göçünde kaçak avlanma ve dere bentleri'},
    {'ad': 'Kafkas Kekliği',
     'bil': 'Tetraogallus caspius',
     'bolge': 'Doğu Anadolu',
     'endemik': False,
     'grup': 'Kuş',
     'iller': ['Ağrı', 'Van', 'Mersin', 'Niğde'],
     'iucn': 'LC',
     'kaynaklar': [('BirdLife International (2024). Species factsheet: Caspian Snowcock Tetraogallus caspius. IUCN geçmişi: 2000-2016 yıllarında LC / '
                    'Lower Risk-LC.',
                    'https://datazone.birdlife.org/species/factsheet/caspian-snowcock-tetraogallus-caspius/details'),
                   ('BirdLife International (2024). Important Bird Area factsheet: Bolkar Mountains (Türkiye) — Caspian Snowcock LC, resident, 30–50 '
                    'breeding pairs (1998).',
                    'https://datazone.birdlife.org/site/factsheet/bolkar-mountains-iba-türkiye/details')],
     'no': 44,
     'tehdit': 'Alpin dağlık kuşakta iklim krizi ve kaçak av'},
    {'ad': 'Sakallı Akbaba',
     'bil': 'Gypaetus barbatus',
     'bolge': 'Doğu Anadolu',
     'endemik': False,
     'grup': 'Kuş',
     'iller': ['Erzurum', 'Kars'],
     'iucn': 'NT',
     'kaynaklar': [('UNEP/CMS/RAPTORS/MOS3/Report/Annex VI/Rev.1 — Raptors MOU Action Plan, Category 1: küresel IUCN Kırmızı Liste durumları (2022) — '
                    'Gypaetus barbatus NT',
                    'https://www.cms.int/sites/default/files/document/Raptors_MOS3_report_Annex%206%20Action%20PlanRev1_EN_0.pdf')],
     'no': 45,
     'tehdit': 'Zehirlenme ve sarp kayalık kanyon rahatsızlıkları'},
    {'ad': 'Van Kertenkelesi',
     'bil': 'Darevskia sapphirina',
     'bolge': 'Doğu Anadolu',
     'endemik': True,
     'grup': 'Sürüngen',
     'iller': ['Van', 'Ağrı'],
     'iucn': 'LC',
     'kaynaklar': [("Akman, B., Yıldız, M. Z., İğci, N., Tel, A. Z., Adızel, Ö., Bulum, E., Göçmen, B. (2016). Van Kertenkelesi Darevskia sapphirina'nın "
                    'Bazı Ekolojik Özellikleri [Some Ecological Features of Van Lizard]. ADYÜTAYAM Dergisi 4(1): 20–32 (1 Haziran 2016).',
                    'https://dergipark.org.tr/en/pub/adyutayam/article/906397'),
                   ('Kaska, Y., Kumlutaş, Y., Avcı, A., Üzüm, N., Yeniyurt, C., Akarsu, F. (2009). Darevskia sapphirina. The IUCN Red List of Threatened '
                    'Species 2009: e.T164770A5924778. doi:10.2305/IUCN.UK.2009.RLTS.T164770A5924778.en',
                    'https://species.wikimedia.org/wiki/Darevskia_sapphirina'),
                   ('Yıldız, M. Z., İğci, N., Akman, B. (2021). Herpetofaunal inventory of Van Province, eastern Anatolia, Turkey. Journal of Threatened '
                    'Taxa 13(2): 17670–17683. doi:10.11609/jott.6959.13.2.17670-17683',
                    'https://threatenedtaxa.org/index.php/JoTT/article/view/6959')],
     'no': 46,
     'tehdit': 'Taşlık volkanik zeminlerin bozulması ve taş toplama'},
    {'ad': 'Van Gölü Martısı',
     'bil': 'Larus armenicus',
     'bolge': 'Doğu Anadolu',
     'endemik': False,
     'grup': 'Kuş',
     'iller': ['Van', 'Ardahan', 'Aksaray'],
     'iucn': 'LC',
     'kaynaklar': [('BirdLife International (2024). Species factsheet: Armenian Gull Larus armenicus. Downloaded from datazone.birdlife.org 22/12/2024. '
                    'Red List geçmişi: 2021 LC; 2016, 2015 NT (A2ab+3b+4ab).',
                    'https://datazone.birdlife.org/species/factsheet/armenian-gull-larus-armenicus/details'),
                   ('BirdLife International (2024). Important Bird Area factsheets (Türkiye): Van Plains (500 çift), Çıldır Lake (1.100 çift), Tuz Lake '
                    '(450–600 çift)',
                    'https://datazone.birdlife.org/site/factsheet/van-plains-iba-türkiye/details'),
                   ("Birds of the World (HBW/Lynx; Cornell): Armenian Gull Larus armenicus — Turkish: Van Gölü Martısı; 2021'de LC'ye düşürüldü",
                    'https://hbw.com/species/armenian-gull-larus-armenicus')],
     'no': 47,
     'tehdit': 'Adalardaki üreme alanlarında su seviyesi değişimi'},
    {'ad': 'Harran Sümbülü',
     'bil': 'Bellevalia harranensis',
     'bolge': 'Güneydoğu Anadolu',
     'endemik': False,
     'grup': 'Bitki',
     'iller': ['Şanlıurfa'],
     'iucn': 'CR',
     'kaynaklar': [],
     'no': 48,
     'tehdit': 'Yoğun sulu tarım, aşırı gübreleme ve drenaj'},
    {'ad': 'Fırat Kaplumbağası',
     'bil': 'Rafetus euphraticus',
     'bolge': 'Güneydoğu Anadolu',
     'endemik': False,
     'grup': 'Sürüngen',
     'iller': ['Şanlıurfa', 'Adıyaman'],
     'iucn': 'EN',
     'kaynaklar': [('Taskavak, E., Atatür, M. K., Ghaffari, H., Meylan, P. A. (2016). Rafetus euphraticus (Daudin 1801) – Euphrates Softshell Turtle. '
                    'Chelonian Research Monographs (Conservation Biology of Freshwater Turtles and Tortoises) 5, Account 098',
                    'https://iucn-tftsg.org/rafetus-euphraticus-098/'),
                   ('Ghaffari, H., Taskavak, E., Türkozan, O., Mobaraki, A. (2017). Rafetus euphraticus. IUCN Red List of Threatened Species 2017: '
                    'e.T19070A1956551. doi:10.2305/IUCN.UK.2017-3.RLTS.T19070A1956551.en',
                    'https://en.wikipedia.org/wiki/Euphrates_softshell_turtle')],
     'no': 49,
     'tehdit': 'Barajlar sebebiyle yuvalama kumsallarının batması'},
    {'ad': 'Kelaynak',
     'bil': 'Geronticus eremita',
     'bolge': 'Güneydoğu Anadolu',
     'endemik': False,
     'grup': 'Kuş',
     'iller': ['Şanlıurfa'],
     'iucn': 'EN',
     'kaynaklar': [('BirdLife International (2024). Species factsheet: Northern Bald Ibis Geronticus eremita. Downloaded from datazone.birdlife.org '
                    '30/12/2024. Kategori: EN (Criteria D).',
                    'https://datazone.birdlife.org/species/factsheet/northern-bald-ibis-geronticus-eremita/summary'),
                   ('Çakmak, E., Akın Pekşen, Ç., Boran, B., Hatipoğlu, T., Bilgin, C. C. (2025). High nuclear genetic diversity of Birecik semi-wild '
                    'population of endangered Bald Ibis (Geronticus eremita) from Turkey. Avian Conservation and Ecology 20(1): 16. '
                    'doi:10.5751/ACE-02835-200116',
                    'https://ace-eco.org/vol20/iss1/art16'),
                   ('Böhm, C., Bowden, C. G. R., Seddon, P. J. (2020). The northern bald ibis Geronticus eremita: history, current status and future '
                    'perspectives. Oryx (Cambridge University Press), doi:10.1017/S0030605320000198',
                    'https://cambridge.org/core/services/aop-cambridge-core/content/view/S0030605320000198'),
                   ("Daily Sabah (2021, 22 Şubat). Endangered Northern Bald Ibis birds released into wild in Turkey (Birecik, Şanlıurfa; IUCN 2018'de "
                    'CR→EN)',
                    'https://www.dailysabah.com/life/environment/endangered-northern-bald-ibis-birds-released-into-wild-in-turkey')],
     'no': 50,
     'tehdit': 'Tarım ilaçları (pestisitler) ve istasyon bağımlılığı'},
    {'ad': 'Şah Kartal',
     'bil': 'Aquila heliaca',
     'bolge': 'Güneydoğu Anadolu',
     'endemik': False,
     'grup': 'Kuş',
     'iller': ['Şanlıurfa', 'Mardin'],
     'iucn': 'VU',
     'kaynaklar': [('UNEP/CMS/RAPTORS/MOS3/Report/Annex VI/Rev.1 — Raptors MOU Action Plan, Category 1: küresel IUCN Kırmızı Liste durumları (2022) — '
                    'Aquila heliaca VU',
                    'https://www.cms.int/sites/default/files/document/Raptors_MOS3_report_Annex%206%20Action%20PlanRev1_EN_0.pdf')],
     'no': 51,
     'tehdit': 'Yaşlı yuvalama ağaçlarının kaybı ve tarım zehirleri'},
    {'ad': 'Mezopotamya Alabalığı',
     'bil': 'Salmo tigridis',
     'bolge': 'Doğu Anadolu',
     'endemik': True,
     'grup': 'Balık',
     'iller': ['Van'],
     'iucn': 'DD',
     'kaynaklar': [('Çiçek, E., Sungur, S., Fricke, R., Seçer, B. (2023). Freshwater lampreys and fishes of Türkiye; an annotated checklist, 2023. '
                    "Turkish Journal of Zoology 47(6): 324–468 (Salmo tigridis Turan, Kottelat & Bektaş, 2011 [E] 'Tigris trout')",
                    'https://treatment.plazi.org/GgServer/html/03F3D57FED27FF97FD5BFA130116FA3F'),
                   ('FishBase: Salmo tigridis — IUCN Red List: DD', 'https://fishbase.se/summary/66235')],
     'no': 52,
     'tehdit': 'Dicle kollarında bentler ve su sıcaklığının yükselmesi'},
    {'ad': 'Mezopotamya Engereği',
     'bil': 'Macrovipera lebetina',
     'bolge': 'Güneydoğu Anadolu',
     'endemik': False,
     'grup': 'Sürüngen',
     'iller': ['Şanlıurfa', 'Diyarbakır', 'Siirt', 'Gaziantep'],
     'iucn': 'LC',
     'kaynaklar': [('Nuridjanov, D., Munkhbayar, K., Giri, V. vd. (2021). Macrovipera lebetina. The IUCN Red List of Threatened Species 2021: '
                    'e.T157295A750117. doi:10.2305/IUCN.UK.2021-3.RLTS.T157295A750117.en',
                    'https://species.wikimedia.org/wiki/Macrovipera_lebetina?uselang=tg'),
                   ('Doğa Bilimleri Dergisi (Turkish Journal of Nature Science) 13(4): 1–4 (2024). Exceptional Winter Activity Record from Blunt-nosed '
                    'Viper (Macrovipera lebetinus) in Türkiye. doi:10.46810/tdfd.1436083',
                    'https://dergipark.org.tr/en/download/article-file/3724879'),
                   ('Coşkun, Y. & Coşkun, M. (2011). New locality records of blunt-nosed viper, Macrovipera lebetina obtusa in central Anatolia, Turkey '
                    '(Serpentes: Viperidae). Cumhuriyet Üniversitesi Fen Fakültesi Fen Bilimleri Dergisi 32(2): 22–26',
                    'https://dergipark.org.tr/en/download/article-file/48830'),
                   ("Vikipedi: Macrovipera lebetinus (IUCN 3.1 Least Concern); EUNIS: Levant viper — Avrupa'da LC",
                    'https://en.wikipedia.org/wiki/Macrovipera_lebetinus')],
     'no': 53,
     'tehdit': 'Vadi habitatı değişimi ve korku kaynaklı itlaf'},
    {'ad': 'Güneydoğu Anadolu Sazanı',
     'bil': 'Barbus esocinus',
     'bolge': 'Güneydoğu Anadolu',
     'endemik': False,
     'grup': 'Balık',
     'iller': ['Diyarbakır', 'Batman', 'Şanlıurfa'],
     'iucn': 'VU',
     'kaynaklar': [('Çiçek, E., Jawad, L., Eagderi, S., Esmaeili, H. R., Mouludi-Saleh, A., Sungur, S., Fricke, R. (2023). Freshwater fishes of Iraq: a '
                    'revised and updated annotated checklist — 2023. Zootaxa 5357(1): 1–49 (Luciobarbus esocinus, s. 16). doi:10.11646/zootaxa.5357.1.1',
                    'https://treatment.plazi.org/GgServer/html/D65887E4FFA4FF8A98C8D216FEE1FA1D'),
                   ('Sayyadzadeh, G. & Esmaeili, H. R. (2024). Freshwater lamprey and fishes of Iran: Reappraisal and updated checklist — Luciobarbus '
                    'esocinus: IUCN VU',
                    'https://zenodo.org/records/14959926')],
     'no': 54,
     'tehdit': 'Fırat-Dicle havzasında baraj bariyerleri ve aşırı avlanma'},
    {'ad': 'Çizgili Sırtlan',
     'bil': 'Hyaena hyaena',
     'bolge': 'Güneydoğu Anadolu',
     'endemik': False,
     'grup': 'Memeli',
     'iller': ['Şanlıurfa', 'Hatay'],
     'iucn': 'NT',
     'kaynaklar': [('UNEP/CMS/COP15/Doc.30.2.2 (17 Ekim 2025). Proposal for the inclusion of the striped hyena (Hyaena hyaena) on Appendix I and II of '
                    'the Convention (Tacikistan ve Özbekistan önerisi).',
                    'https://www.cms.int/sites/default/files/document/2025-11/cms_cop15_doc.30.2.2_listing-proposal-striped-hyena_e_0.pdf'),
                   ('Çoğal, M., İlemin, Y., Sözen, M. (2021). Status and distribution of the Striped Hyaena, Hyaena hyaena, in Turkey: an updated '
                    'assessment (Carnivora: Mammalia). Turkish Journal of Zoology 45(2): 131–141. doi:10.3906/zoo-2007-8',
                    'https://journals.tubitak.gov.tr/zoology/vol45/iss2/6/'),
                   ('Rufford Foundation: Tezel, Ş. B. — Community-Led Conservation of the Striped Hyena (Hyaena hyaena) in Southeastern Anatolia, '
                    'Türkiye (proje sayfası)',
                    'https://www.rufford.org/projects/seyma-beril-tezel/community-led-conservation-of-the-striped-hyena-hyaena-hyaena-in-southeastern-anatolia-t%C3%BCrkiye/')],
     'no': 55,
     'tehdit': 'İkincil zehirlenme, mağara tahribatı ve kaçak av'},
]


IL_KOORD = {
    'Adana': (37.0, 35.3213),
    'Adıyaman': (37.764, 38.276),
    'Afyon': (38.751, 30.539),
    'Aksaray': (38.369, 34.029),
    'Amasya': (40.65, 35.833),
    'Ankara': (39.933, 32.85),
    'Antalya': (36.887, 30.703),
    'Ardahan': (41.1105, 42.7022),
    'Artvin': (41.183, 41.817),
    'Aydın': (37.844, 27.844),
    'Ağrı': (39.719, 43.051),
    'Balıkesir': (39.648, 27.883),
    'Bartın': (41.636, 32.338),
    'Batman': (37.881, 41.135),
    'Bayburt': (40.257, 40.224),
    'Bilecik': (40.143, 29.979),
    'Bingöl': (38.886, 40.498),
    'Bitlis': (38.401, 42.107),
    'Bolu': (40.735, 31.607),
    'Burdur': (37.724, 30.283),
    'Bursa': (40.182, 29.067),
    'Denizli': (37.776, 29.086),
    'Diyarbakır': (37.924, 40.211),
    'Düzce': (40.836, 31.159),
    'Edirne': (41.677, 26.554),
    'Elazığ': (38.675, 39.213),
    'Erzincan': (39.747, 39.493),
    'Erzurum': (39.909, 41.277),
    'Eskişehir': (39.777, 30.523),
    'Gaziantep': (37.066, 37.383),
    'Giresun': (40.915, 38.389),
    'Gümüşhane': (40.46, 39.471),
    'Hakkari': (37.574, 43.736),
    'Hatay': (36.202, 36.161),
    'Isparta': (37.764, 30.556),
    'Iğdır': (39.921, 44.044),
    'Kahramanmaraş': (37.587, 36.926),
    'Karabük': (41.199, 32.624),
    'Karaman': (37.181, 33.215),
    'Kars': (40.603, 43.097),
    'Kastamonu': (41.372, 33.779),
    'Kayseri': (38.722, 35.483),
    'Kilis': (36.718, 37.116),
    'Kocaeli': (40.767, 29.917),
    'Konya': (37.866, 32.483),
    'Kütahya': (39.416, 29.983),
    'Kırklareli': (41.733, 27.223),
    'Kırıkkale': (39.846, 33.515),
    'Kırşehir': (39.145, 34.162),
    'Malatya': (38.355, 38.318),
    'Manisa': (38.618, 27.424),
    'Mardin': (37.321, 40.726),
    'Mersin': (36.8, 34.633),
    'Muğla': (37.215, 28.366),
    'Muş': (38.733, 41.5),
    'Nevşehir': (38.624, 34.714),
    'Niğde': (37.967, 34.683),
    'Ordu': (40.983, 37.883),
    'Osmaniye': (37.074, 36.247),
    'Rize': (41.022, 40.525),
    'Sakarya': (40.786, 30.405),
    'Samsun': (41.292, 36.332),
    'Siirt': (37.933, 41.95),
    'Sinop': (42.0, 35.15),
    'Sivas': (39.748, 37.016),
    'Tekirdağ': (40.982, 27.485),
    'Tokat': (40.316, 36.553),
    'Trabzon': (41.001, 39.717),
    'Tunceli': (39.107, 39.543),
    'Uşak': (38.677, 29.405),
    'Van': (38.5, 43.416),
    'Yalova': (40.655, 29.276),
    'Yozgat': (39.82, 34.808),
    'Zonguldak': (41.453, 31.793),
    'Çanakkale': (40.155, 26.655),
    'Çankırı': (40.6, 33.616),
    'Çorum': (40.548, 34.953),
    'İstanbul': (41.008, 28.978),
    'İzmir': (38.419, 27.129),
    'Şanlıurfa': (37.159, 38.797),
    'Şırnak': (37.516, 42.461),
}


IUCN_RENK = {"CR": "#F85149", "EN": "#F0883E", "VU": "#D29922", "NT": "#3FB950", "LC": "#58A6FF", "DD": "#8B949E", "NE": "#6E7681"}
IUCN_AD = {"CR": "Kritik Tehlike (CR)", "EN": "Tehlikede (EN)", "VU": "Hassas (VU)", "NT": "Tehdide Yakın (NT)",
           "LC": "Asgari Endişe (LC)", "DD": "Yetersiz Veri (DD)", "NE": "Değerlendirilmedi (NE)"}
IUCN_SIRA = ["CR", "EN", "VU", "NT", "LC", "DD", "NE"]
BOLGELER = ["Karadeniz", "Marmara", "Ege", "Akdeniz", "İç Anadolu", "Doğu Anadolu", "Güneydoğu Anadolu"]
ALTLIKLAR = {
    "Koyu (CARTO Dark Matter)": "carto-darkmatter",
    "Açık (CARTO Positron)": "carto-positron",
    "Sokak (OpenStreetMap)": "open-street-map",
    "Boş zemin": "white-bg",
}
TEHDIT_KURALLARI = [
    ("Habitat kaybı / parçalanma", r"habitat|tahrib|yapılaş|konutlaş|kentsel|yerleşim|açma|sürül|genişle|makilik|kesim|mera dönüş|bozul|batma|parçalan"),
    ("Aşırı toplama / avlanma / kaçakçılık", r"toplama|toplan|sökü|avlan|avcılık|kaçak|kaçakç|itlaf|salep|ticar"),
    ("Kirlilik / zehirlenme", r"kirlilik|ötrofik|zehir|pestisit|herbisit|gübre|tarım ilaç|tuzlan"),
    ("Su kaynağı kaybı / kuraklık", r"kuraklık|drenaj|taban suyu|su seviye|yeraltı suyu|çekilm|sulu tarım|çöküş|kuruması|kurutul"),
    ("Altyapı (HES, baraj, yol, taş ocağı, enerji hattı)", r"HES|baraj|bent|taş ocak|yol|otoyol|enerji"),
    ("İklim değişikliği / yangın", r"iklim|yangın"),
    ("Aşırı otlatma", r"otlat|çit"),
    ("Dar yayılış / genetik darboğaz", r"genetik|darboğaz|dar karstik|sınırlı yayılış|dar habitat"),
    ("Turizm / insan rahatsızlığı", r"turizm|insan|ışık|rahats"),
    ("İstilacı tür", r"istilacı"),
]

YENI_API = tuple(int(x) for x in st.__version__.split(".")[:2]) >= (1, 50)

st.markdown("""
<style>
.baslik{font-size:2.1rem;font-weight:800;margin-bottom:.2rem}
.alt{color:#8b949e;margin-bottom:1rem}
.rozet{display:inline-block;padding:2px 12px;border-radius:20px;font-weight:700;color:#000}
</style>
""", unsafe_allow_html=True)


def grafik(fig):
    if YENI_API:
        st.plotly_chart(fig, width="stretch")
    else:
        st.plotly_chart(fig, use_container_width=True)


def tablo(df):
    if YENI_API:
        st.dataframe(df, width="stretch", hide_index=True)
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)


def baslik(metin, alt=None):
    st.markdown(f'<div class="baslik">{metin}</div>', unsafe_allow_html=True)
    if alt:
        st.markdown(f'<div class="alt">{alt}</div>', unsafe_allow_html=True)


def tehdit_kategorileri(metin):
    sonuc = [ad for ad, kural in TEHDIT_KURALLARI if re.search(kural, metin, re.IGNORECASE)]
    return sonuc or ["Diğer"]


@st.cache_data
def veri_yukle():
    df = pd.DataFrame(TURLER).rename(columns={
        "no": "Tur_ID", "ad": "Tur_Adi", "bil": "Bilimsel_Adi", "grup": "Tur_Grubu", "bolge": "Bolge",
        "iucn": "IUCN_Kategorisi", "endemik": "Endemik", "tehdit": "Tehdit_Metni", "iller": "Iller", "kaynaklar": "Kaynaklar"})
    df["Tehdit_Kategorileri"] = df["Tehdit_Metni"].apply(tehdit_kategorileri)
    df["Siddet_Puani"] = df["IUCN_Kategorisi"].map({"CR": 4, "EN": 3, "VU": 2, "NT": 1, "LC": 0})
    df["Endemik_Durum"] = np.where(df["Endemik"], "Endemik", "Endemik değil")
    return df


veri_df = veri_yukle()


def il_noktalari(df):
    satir = []
    for _, r in df.iterrows():
        for il in r["Iller"]:
            enlem, boylam = IL_KOORD[il]
            satir.append(dict(Tur_ID=r["Tur_ID"], Tur_Adi=r["Tur_Adi"], Bilimsel_Adi=r["Bilimsel_Adi"], Il=il, Bolge=r["Bolge"],
                              IUCN_Kategorisi=r["IUCN_Kategorisi"], Tur_Grubu=r["Tur_Grubu"], Enlem=enlem, Boylam=boylam))
    return pd.DataFrame(satir)


def cakisanlari_ayir(df):
    d = df.copy()
    grup = d.groupby(["Enlem", "Boylam"])
    sira = grup.cumcount().to_numpy()
    boyut = grup["Enlem"].transform("size").to_numpy()
    aci = 2 * np.pi * sira / np.maximum(boyut, 1)
    yaricap = np.where(boyut > 1, 0.07, 0.0)
    d["Enlem"] = d["Enlem"].to_numpy() + yaricap * np.sin(aci)
    d["Boylam"] = d["Boylam"].to_numpy() + yaricap * np.cos(aci) * 1.3
    return d


def harita(df, **kw):
    df = cakisanlari_ayir(df)
    kw.setdefault("opacity", 0.9)
    cizici = getattr(px, "scatter_map", None) or px.scatter_mapbox
    return cizici(df, **kw)


def harita_stil(fig):
    stil = ALTLIKLAR.get(st.session_state.get("harita_altlik", "Koyu (CARTO Dark Matter)"), "carto-darkmatter")
    kenar = dict(margin=dict(r=0, t=40, l=0, b=0))
    if hasattr(px, "scatter_map"):
        fig.update_layout(map_style=stil, **kenar)
    else:
        fig.update_layout(mapbox_style=stil, **kenar)


@st.cache_data(show_spinner=False, ttl=86400)
def gorsel_bul(bilimsel_ad):
    temiz = re.sub(r"\s*\(.*$", "", bilimsel_ad)
    temiz = re.sub(r"\s+(subsp|var)\.?\s.*$", "", temiz).strip()
    adaylar = [temiz, " ".join(temiz.split()[:2])]
    esanlam = re.search(r"syn\.\s*([A-Z][a-z]+ [a-z]+)", bilimsel_ad)
    if esanlam:
        adaylar.append(esanlam.group(1))
    gorulen = []
    for dil in ("en", "tr"):
        for ad in adaylar:
            if not ad or (dil, ad) in gorulen:
                continue
            gorulen.append((dil, ad))
            adres = f"https://{dil}.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(ad.replace(" ", "_"))
            try:
                istek = urllib.request.Request(adres, headers={"User-Agent": "tur-dagilim-haritasi/1.0"})
                with urllib.request.urlopen(istek, timeout=6) as yanit:
                    ozet = json.loads(yanit.read().decode("utf-8"))
            except Exception:
                continue
            if ozet.get("type") == "disambiguation":
                continue
            kucuk = (ozet.get("thumbnail") or {}).get("source")
            buyuk = (ozet.get("originalimage") or {}).get("source")
            kaynak = re.sub(r"/\d+px-", "/960px-", kucuk) if kucuk else buyuk
            if kaynak:
                sayfa = ((ozet.get("content_urls") or {}).get("desktop") or {}).get("page", "")
                return {"url": kaynak, "yedek": kucuk or buyuk, "sayfa": sayfa}
    return None


def permutasyon_ki_kare(a, b, n=5000, seed=42):
    ai, _ = pd.factorize(np.asarray(a))
    bi, _ = pd.factorize(np.asarray(b))
    na, nb = ai.max() + 1, bi.max() + 1

    def ki(bk):
        t = np.bincount(ai * nb + bk, minlength=na * nb).reshape(na, nb).astype(float)
        e = np.outer(t.sum(1), t.sum(0)) / t.sum()
        return ((t - e) ** 2 / e).sum()

    gozlenen = ki(bi)
    rng = np.random.default_rng(seed)
    say = sum(ki(rng.permutation(bi)) >= gozlenen - 1e-9 for _ in range(n))
    p = (say + 1) / (n + 1)
    v = np.sqrt(gozlenen / (len(ai) * max(min(na - 1, nb - 1), 1)))
    return gozlenen, p, v


def yorum(p):
    return "anlamlı (p < 0,05)" if p < 0.05 else "anlamlı değil (p ≥ 0,05)"


def indirme_tablosu(df):
    d = df[["Tur_ID", "Tur_Adi", "Bilimsel_Adi", "Tur_Grubu", "Bolge", "Iller", "IUCN_Kategorisi", "Endemik", "Tehdit_Metni"]].copy()
    d["Iller"] = d["Iller"].apply(", ".join)
    d["Tehdit_Kategorileri"] = df["Tehdit_Kategorileri"].apply("; ".join)
    return d


with st.sidebar:
    st.markdown("## Tehdit Altındaki Türler")
    menu = st.radio("Modül seçin:", [
        "Ana Sayfa ve Veri Özeti",
        "Bölgesel Analiz",
        "Tür Dağılım Haritası",
        "Canlı Animasyon Galerisi",
        "İstatistik ve Hipotez Testleri",
        "Kaynakça ve Veri İndirme",
    ])
    st.markdown("---")
    st.selectbox("Harita altlığı:", list(ALTLIKLAR.keys()), key="harita_altlik",
                 help="Harita boş görünüyorsa Sokak (OpenStreetMap) veya Boş zemin seçeneğini deneyin.")
    st.markdown("---")
    st.caption("TÜBİTAK 2204-A Lise Öğrencileri Araştırma Projeleri Yarışması")

if menu == "Ana Sayfa ve Veri Özeti":
    baslik("Türkiye'de Tehdit Altındaki Türler", "7 coğrafi bölgeden 55 tür, IUCN kategorileri, tehdit faktörleri ve haritalar")
    kol = st.columns(6)
    kol[0].metric("Toplam tür", len(veri_df))
    for k, c in zip(["CR", "EN", "VU"], kol[1:4]):
        c.metric(IUCN_AD[k], int((veri_df["IUCN_Kategorisi"] == k).sum()))
    kol[4].metric("Endemik", int(veri_df["Endemik"].sum()))
    kol[5].metric("Bölge", veri_df["Bolge"].nunique())

    sol, sag = st.columns(2)
    with sol:
        sayim = veri_df["IUCN_Kategorisi"].value_counts().reindex(IUCN_SIRA).dropna().reset_index()
        sayim.columns = ["IUCN", "Tür Sayısı"]
        grafik(px.bar(sayim, x="IUCN", y="Tür Sayısı", color="IUCN", color_discrete_map=IUCN_RENK, text="Tür Sayısı",
                      title="IUCN kategorilerine göre tür sayısı"))
    with sag:
        ct = veri_df.groupby(["Tur_Grubu", "IUCN_Kategorisi"]).size().reset_index(name="Tür Sayısı")
        grafik(px.bar(ct, x="Tur_Grubu", y="Tür Sayısı", color="IUCN_Kategorisi", color_discrete_map=IUCN_RENK,
                      category_orders={"IUCN_Kategorisi": IUCN_SIRA}, title="Tür grubuna göre IUCN dağılımı"))
    grafik(px.sunburst(veri_df, path=["Bolge", "Tur_Grubu", "IUCN_Kategorisi"], title="Bölge, tür grubu ve IUCN kategorisi", height=560))

    st.markdown("### Tür tablosu")
    f1, f2, f3 = st.columns(3)
    gruplar = sorted(veri_df["Tur_Grubu"].unique())
    sb = f1.multiselect("Bölge", BOLGELER, default=BOLGELER)
    si = f2.multiselect("IUCN", IUCN_SIRA, default=IUCN_SIRA)
    sg = f3.multiselect("Tür grubu", gruplar, default=gruplar)
    sec = veri_df[veri_df["Bolge"].isin(sb) & veri_df["IUCN_Kategorisi"].isin(si) & veri_df["Tur_Grubu"].isin(sg)]
    tablo(indirme_tablosu(sec)[["Tur_ID", "Tur_Adi", "Bilimsel_Adi", "Tur_Grubu", "Bolge", "IUCN_Kategorisi", "Endemik", "Tehdit_Metni"]])

elif menu == "Bölgesel Analiz":
    baslik("Bölgesel Analiz")
    secim = st.selectbox("Bölge:", ["Tüm Türkiye"] + BOLGELER)
    alt = veri_df if secim == "Tüm Türkiye" else veri_df[veri_df["Bolge"] == secim]
    st.caption("Noktalar tür-il kayıtlarını gösterir ve il merkezine konumlandırılmıştır.")
    nokta = il_noktalari(alt)
    fig = harita(nokta, lat="Enlem", lon="Boylam", color="IUCN_Kategorisi", color_discrete_map=IUCN_RENK,
                 category_orders={"IUCN_Kategorisi": IUCN_SIRA}, hover_name="Tur_Adi",
                 hover_data={"Bilimsel_Adi": True, "Il": True, "Bolge": True, "Tur_Grubu": True, "Enlem": False, "Boylam": False},
                 zoom=4.6 if secim == "Tüm Türkiye" else 5.6, height=620,
                 center={"lat": float(nokta["Enlem"].mean()), "lon": float(nokta["Boylam"].mean())},
                 title=f"{secim}: {len(alt)} tür, {len(nokta)} tür-il kaydı")
    fig.update_traces(marker=dict(size=15))
    harita_stil(fig)
    grafik(fig)

    sol, sag = st.columns(2)
    with sol:
        bz = veri_df.groupby(["Bolge", "IUCN_Kategorisi"]).size().reset_index(name="Tür Sayısı")
        grafik(px.bar(bz, x="Bolge", y="Tür Sayısı", color="IUCN_Kategorisi", color_discrete_map=IUCN_RENK,
                      category_orders={"Bolge": BOLGELER, "IUCN_Kategorisi": IUCN_SIRA}, title="Bölgelere göre IUCN dağılımı"))
    with sag:
        isi = pd.crosstab(veri_df["Bolge"], veri_df["Tur_Grubu"]).reindex(BOLGELER)
        grafik(px.imshow(isi, text_auto=True, aspect="auto", color_continuous_scale="YlOrRd", title="Bölge ve tür grubu (tür sayısı)"))

    st.markdown(f"### {secim} türleri")
    sirali = alt.sort_values("IUCN_Kategorisi", key=lambda s: s.map({k: i for i, k in enumerate(IUCN_SIRA)}))
    for _, t in sirali.iterrows():
        with st.expander(f"{t['IUCN_Kategorisi']} - {t['Tur_Adi']} ({t['Bilimsel_Adi']})"):
            st.markdown(f"**Grup:** {t['Tur_Grubu']}  \n**Bölge:** {t['Bolge']}  \n**İller:** {', '.join(t['Iller'])}  \n**{t['Endemik_Durum']}**")
            st.markdown(f"**Tehdit:** {t['Tehdit_Metni']}")

elif menu == "Tür Dağılım Haritası":
    baslik("Tür Dağılım Haritası")
    etiketler = {f"{r.Tur_Adi} ({r.Bilimsel_Adi})": r.Tur_ID for r in veri_df.itertuples()}
    secilen = st.selectbox("Tür seçin:", sorted(etiketler))
    t = veri_df[veri_df["Tur_ID"] == etiketler[secilen]].iloc[0]
    renk = IUCN_RENK[t["IUCN_Kategorisi"]]

    sol, sag = st.columns([1, 2])
    with sol:
        gorsel = gorsel_bul(t["Bilimsel_Adi"])
        if gorsel:
            st.image(gorsel["url"], caption=f"{t['Tur_Adi']} ({t['Bilimsel_Adi']})")
            if gorsel["sayfa"]:
                st.markdown(f"[Görselin kaynağı: Vikipedi / Wikimedia Commons]({gorsel['sayfa']})")
        else:
            st.caption("Bu tür için görsel bulunamadı.")
        st.markdown(f"<span class='rozet' style='background:{renk}'>{IUCN_AD[t['IUCN_Kategorisi']]}</span>", unsafe_allow_html=True)
        st.markdown(f"## {t['Tur_Adi']}")
        st.markdown(f"*{t['Bilimsel_Adi']}*")
        st.markdown(f"**Grup:** {t['Tur_Grubu']}  \n**Bölge:** {t['Bolge']}  \n**İller:** {', '.join(t['Iller'])}  \n**{t['Endemik_Durum']}**")
        st.markdown(f"**Tehdit:** {t['Tehdit_Metni']}")
        st.markdown("**Tehdit kategorileri:** " + ", ".join(t["Tehdit_Kategorileri"]))
        with st.expander("Kaynaklar"):
            if t["Kaynaklar"]:
                for kunye, adres in t["Kaynaklar"]:
                    st.markdown(f"- {kunye}" + (f" [{adres}]({adres})" if adres else ""))
            else:
                st.caption("Bu tür için kaynak eklenmedi.")
    with sag:
        nokta = il_noktalari(veri_df[veri_df["Tur_ID"] == t["Tur_ID"]])
        aralik = max(nokta["Enlem"].max() - nokta["Enlem"].min(), (nokta["Boylam"].max() - nokta["Boylam"].min()) * 0.8)
        zoom = 8.0 if aralik < 0.5 else 6.8 if aralik < 2 else 6.0 if aralik < 4 else 5.3
        fig = harita(nokta, lat="Enlem", lon="Boylam", hover_name="Il", color_discrete_sequence=[renk], zoom=zoom, height=620,
                     center={"lat": float(nokta["Enlem"].mean()), "lon": float(nokta["Boylam"].mean())},
                     title=f"{t['Tur_Adi']}: {', '.join(nokta['Il'])}")
        fig.update_traces(marker=dict(size=20))
        harita_stil(fig)
        grafik(fig)

elif menu == "Canlı Animasyon Galerisi":
    ANIM_HTML = r"""<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:#05080c;font-family:'Segoe UI',system-ui,sans-serif;color:#fff;overflow:hidden}
#app{position:relative;width:100%;height:100vh;overflow:hidden;background:#05080c}
.bg,.ph{position:absolute;inset:0;background-size:cover;background-position:center;opacity:0;transition:opacity 1.4s ease}
.bg{filter:blur(38px) brightness(.45) saturate(1.3);transform:scale(1.2)}
.ph.on,.bg.on{opacity:1}
.ph{background-size:contain;background-repeat:no-repeat;filter:drop-shadow(0 20px 60px rgba(0,0,0,.7))}
.ph.on{animation:kb var(--dur,9s) ease-in-out forwards}
@keyframes kb{from{transform:scale(1) translate(0,0)}to{transform:scale(1.12) translate(var(--tx,2%),var(--ty,1%))}}
.vig{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,transparent 35%,rgba(0,0,0,.65) 100%),linear-gradient(to top,rgba(0,0,0,.92) 0%,rgba(0,0,0,.35) 38%,transparent 62%);pointer-events:none}
#fb{position:absolute;inset:0;display:none;align-items:center;justify-content:center;flex-direction:column;gap:14px;font-size:2.4rem;opacity:.9}
#fb small{font-size:.95rem;color:#9fb0c0;letter-spacing:.04em}
.info{position:absolute;left:4%;right:4%;bottom:12%;max-width:900px}
.rozet{display:inline-flex;align-items:center;gap:10px;padding:6px 14px;border-radius:30px;font-weight:700;font-size:.85rem;letter-spacing:.08em;background:rgba(0,0,0,.45);border:1.5px solid var(--c);color:var(--c);backdrop-filter:blur(8px);animation:up .8s .1s both}
.rozet i{width:9px;height:9px;border-radius:50%;background:var(--c);box-shadow:0 0 12px var(--c);animation:pulse 1.6s infinite}
@keyframes pulse{50%{transform:scale(1.7);opacity:.5}}
h1{font-size:clamp(2rem,5.2vw,4.2rem);line-height:1.05;margin:14px 0 6px;font-weight:800;text-shadow:0 4px 24px rgba(0,0,0,.8)}
h1 span{display:inline-block;opacity:0;animation:harf .55s both}
@keyframes harf{from{opacity:0;transform:translateY(24px) rotateX(70deg);filter:blur(6px)}to{opacity:1;transform:none;filter:none}}
.lat{font-size:clamp(1.05rem,2.2vw,1.6rem);font-style:italic;color:#ffd58a;animation:up .8s .5s both}
.en{font-size:.95rem;color:#b8c7d6;margin-top:4px;animation:up .8s .65s both}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px;animation:up .8s .8s both}
.meta b{padding:4px 11px;border-radius:6px;background:rgba(255,255,255,.12);backdrop-filter:blur(6px);font-weight:500;font-size:.82rem}
.oz{margin-top:12px;max-width:720px;font-size:.9rem;line-height:1.55;color:#d6e0ea;animation:up .8s 1s both}
.kay{margin-top:8px;font-size:.7rem;color:#8da0b3;animation:up .8s 1.1s both}
.kay a{color:#8ec5ff}
@keyframes up{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
.skala{position:absolute;right:4%;top:6%;display:flex;flex-direction:column;gap:6px;animation:up 1s .3s both}
.skala div{width:46px;text-align:center;padding:5px 0;border-radius:6px;font-size:.72rem;font-weight:700;background:rgba(255,255,255,.08);color:#7d8ea0;transition:.5s}
.skala div.a{color:#000;background:var(--c);transform:scale(1.25);box-shadow:0 0 22px var(--c)}
.sayac{position:absolute;left:4%;top:6%;font-size:.85rem;color:#b8c7d6;letter-spacing:.15em}
#bar{position:absolute;left:0;bottom:0;height:4px;background:linear-gradient(90deg,#3fb950,#58a6ff);width:0}
.kon{position:absolute;left:50%;transform:translateX(-50%);bottom:3.2%;display:flex;gap:10px;align-items:center;flex-wrap:wrap;justify-content:center;background:rgba(10,14,20,.6);padding:8px 14px;border-radius:40px;backdrop-filter:blur(12px);border:1px solid rgba(255,255,255,.1)}
.kon button{background:rgba(255,255,255,.1);border:0;color:#fff;padding:0 16px;height:36px;border-radius:18px;font-size:.85rem;cursor:pointer;transition:.2s}
.kon button:hover{background:#58a6ff;transform:scale(1.1)}
.kon select,.kon label{background:rgba(255,255,255,.1);color:#fff;border:0;border-radius:8px;padding:6px 8px;font-size:.78rem}
.kon select option{color:#000}
.kon label{display:flex;gap:5px;align-items:center;cursor:pointer}
#yuk{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:#05080c;z-index:9;font-size:1rem;color:#9fb0c0;transition:opacity .8s}
</style></head><body>
<div id="app">
 <div id="yuk">Fotoğraflar Vikipedi'den yükleniyor</div>
 <div class="bg" id="bgA"></div><div class="bg" id="bgB"></div>
 <div class="ph" id="phA"></div><div class="ph" id="phB"></div>
 <div id="fb"><span id="fbe"></span><small>Bu tür için Vikipedi'de fotoğraf bulunamadı</small></div>
 <div class="vig"></div>
 <div class="sayac" id="say"></div>
 <div class="skala" id="skala"></div>
 <div class="info" id="info"></div>
 <div class="kon">
  <button id="geri" title="Önceki">Geri</button><button id="oyn" title="Oynat/Durdur">Durdur</button><button id="ileri" title="Sonraki">İleri</button>
  <select id="fg"><option value="">Tüm gruplar</option></select>
  <select id="fi"><option value="">Tüm IUCN</option><option>CR</option><option>EN</option><option>VU</option><option>NT</option><option>LC</option><option>DD</option><option>NE</option></select>
  <select id="hz"><option value="6000">Hızlı</option><option value="9000" selected>Normal</option><option value="14000">Yavaş</option></select>
  <label><input type="checkbox" id="sf"> Yalnız fotoğraflılar</label>
 </div>
 <div id="bar"></div>
</div>
<script>
const VERI = __DATA__;
const RENK={CR:"#F85149",EN:"#F0883E",VU:"#D29922",NT:"#3FB950",LC:"#58A6FF",DD:"#8B949E",NE:"#8B949E"};
const IUCN_AD={CR:"Kritik Tehlike Altında",EN:"Tehlikede",VU:"Hassas",NT:"Tehdide Yakın",LC:"Asgari Endişe",DD:"Yetersiz Veri",NE:"Değerlendirilmedi"};
const $=id=>document.getElementById(id);
const cache=new Map();
let liste=[],idx=0,oynat=true,katman=0,timer=null,basla=0,sure=9000,gecis=0;

function adaylar(b){
  const t=b.replace(/\s*\(.*$/,"").replace(/\s+(subsp|var|ssp|f)\.?\s.*$/i,"").trim();
  const iki=t.split(/\s+/).slice(0,2).join(" ");
  return [...new Set([b,t,iki])];
}
async function getir(url){
  const c=new AbortController(),tm=setTimeout(()=>c.abort(),9000);
  try{const r=await fetch(url,{signal:c.signal,headers:{Accept:"application/json"}});if(!r.ok)return null;return await r.json();}
  catch(e){return null}finally{clearTimeout(tm)}
}
function foto(tur){
  if(cache.has(tur.bil))return cache.get(tur.bil);
  const p=(async()=>{
    const sonuc={img:null,thumb:null,tr:null,en:null,oz:null,url:null};
    for(const ad of adaylar(tur.bil)){
      const k=encodeURIComponent(ad.replace(/ /g,"_"));
      const [en,tr]=await Promise.all([
        getir("https://en.wikipedia.org/api/rest_v1/page/summary/"+k+"?redirect=true"),
        getir("https://tr.wikipedia.org/api/rest_v1/page/summary/"+k+"?redirect=true")]);
      const ok=s=>s&&s.type!=="disambiguation";
      if(ok(tr)){sonuc.tr=tr.title;sonuc.oz=tr.extract||null;sonuc.url=sonuc.url||(tr.content_urls&&tr.content_urls.desktop.page);
        if(tr.thumbnail&&!sonuc.thumb){sonuc.thumb=tr.thumbnail.source;sonuc.url=tr.content_urls.desktop.page}}
      if(ok(en)){sonuc.en=en.title;
        if(en.thumbnail&&!sonuc.thumb){sonuc.thumb=en.thumbnail.source;sonuc.url=en.content_urls.desktop.page}
        if(!sonuc.url)sonuc.url=en.content_urls&&en.content_urls.desktop.page;}
      if(sonuc.thumb){sonuc.img=sonuc.thumb.replace(/\/(\d+)px-/,"/960px-");break}
    }
    return sonuc;
  })();
  cache.set(tur.bil,p);return p;
}
function suz(){
  const g=$("fg").value,i=$("fi").value;
  liste=VERI.filter(t=>(!g||t.grup===g)&&(!i||t.iucn===i));
  idx=0;
}
function harfler(ad){
  return [...ad].map((h,k)=>`<span style="animation-delay:${.25+k*.035}s">${h===" "?"&nbsp;":h}</span>`).join("");
}
function esc(s){return String(s).replace(/[&<>"]/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[m]))}
async function goster(){
  if(!liste.length){$("info").innerHTML="<h1>Sonuç yok</h1>";return}
  const my=++gecis,t=liste[idx];
  const f=await foto(t);
  if(my!==gecis)return;
  if($("sf").checked&&!f.img&&atla<liste.length){atla++;idx=(idx+1)%liste.length;return goster();}
  atla=0;
  const c=RENK[t.iucn]||"#8B949E";
  document.documentElement.style.setProperty("--c",c);
  const yeni=katman^1,P=[$("phA"),$("phB")],B=[$("bgA"),$("bgB")];
  P[katman].classList.remove("on");B[katman].classList.remove("on");
  if(f.img){
    $("fb").style.display="none";
    const im=new Image();
    im.onerror=()=>{P[yeni].style.backgroundImage=`url("${f.thumb}")`;B[yeni].style.backgroundImage=`url("${f.thumb}")`};
    im.src=f.img;
    P[yeni].style.backgroundImage=B[yeni].style.backgroundImage=`url("${f.img}")`;
    const d=[[2,1],[-2,1],[2,-1],[-2,-1]][Math.floor(Math.random()*4)];
    P[yeni].style.setProperty("--tx",d[0]+"%");P[yeni].style.setProperty("--ty",d[1]+"%");
    P[yeni].style.setProperty("--dur",(sure/1000+2)+"s");
    P[yeni].classList.remove("on");void P[yeni].offsetWidth;
    P[yeni].classList.add("on");B[yeni].classList.add("on");
  }else{
    $("fb").style.display="flex";$("fbe").textContent=t.grup;
  }
  katman=yeni;
  $("info").innerHTML=`
   <div class="rozet"><i></i>${t.iucn} · ${IUCN_AD[t.iucn]||""}</div>
   <h1>${harfler(t.ad)}</h1>
   <div class="lat">${esc(t.bil)}</div>
   ${f.en?`<div class="en">İngilizce ad: ${esc(f.en)}${f.tr&&f.tr!==t.ad?` · Vikipedi (TR) başlığı: ${esc(f.tr)}`:""}</div>`:""}
   <div class="meta"><b>${esc(t.grup)}</b><b>${esc(t.bolge)}</b><b>${esc(t.iller)}</b>${t.endemik?"<b>Endemik</b>":""}</div>
   ${f.oz?`<div class="oz">${esc(f.oz.length>260?f.oz.slice(0,257)+"…":f.oz)}</div>`:""}
   <div class="kay">${f.img?`Fotoğraf: Vikipedi / Wikimedia Commons — <a href="${f.url}" target="_blank" rel="noopener">kaynak sayfa ve telif bilgisi</a>`:"Fotoğraf bulunamadı"}</div>`;
  $("skala").innerHTML=["CR","EN","VU","NT","LC"].map(k=>`<div class="${k===t.iucn?"a":""}" style="--c:${RENK[k]}">${k}</div>`).join("");
  $("say").textContent=String(idx+1).padStart(2,"0")+" / "+String(liste.length).padStart(2,"0");
  foto(liste[(idx+1)%liste.length]);foto(liste[(idx+2)%liste.length]);
  basla=performance.now();
}
let atla=0;
function dongu(ts){
  if(oynat&&basla){
    const o=Math.min((performance.now()-basla)/sure,1);
    $("bar").style.width=(o*100)+"%";
    if(o>=1){basla=0;sonraki(1);}
  }
  requestAnimationFrame(dongu);
}
function sonraki(y){idx=(idx+y+liste.length)%liste.length;$("bar").style.width="0";basla=0;goster()}
$("ileri").onclick=()=>sonraki(1);$("geri").onclick=()=>sonraki(-1);
$("oyn").onclick=()=>{oynat=!oynat;$("oyn").textContent=oynat?"Durdur":"Oynat";if(oynat&&!basla)basla=performance.now()};
$("hz").onchange=e=>{sure=+e.target.value};
$("fg").onchange=$("fi").onchange=()=>{suz();goster()};
document.addEventListener("keydown",e=>{if(e.key==="ArrowRight")sonraki(1);else if(e.key==="ArrowLeft")sonraki(-1);else if(e.key===" "){e.preventDefault();$("oyn").click()}});
(async()=>{
  [...new Set(VERI.map(t=>t.grup))].sort().forEach(g=>{const o=document.createElement("option");o.value=o.textContent=g;$("fg").appendChild(o)});
  suz();
  await foto(liste[0]);
  $("yuk").style.opacity=0;setTimeout(()=>$("yuk").style.display="none",800);
  await goster();requestAnimationFrame(dongu);
})();
</script></body></html>
"""
    baslik("Canlı Animasyon Galerisi")
    st.caption("Fotoğraflar tarayıcıda, bilimsel ad üzerinden Vikipedi ve Wikimedia Commons'tan çekilir; internet bağlantısı gerekir. "
               "Sol ve sağ ok tuşları ile boşluk tuşu da kullanılabilir.")
    kayit = [{"ad": r["Tur_Adi"], "bil": r["Bilimsel_Adi"], "grup": r["Tur_Grubu"], "iucn": r["IUCN_Kategorisi"],
              "bolge": r["Bolge"], "iller": ", ".join(r["Iller"]), "endemik": bool(r["Endemik"])} for _, r in veri_df.iterrows()]
    html = ANIM_HTML.replace("__DATA__", json.dumps(kayit, ensure_ascii=False).replace("</", "<\\/"))
    components.html(html, height=740, scrolling=False)

elif menu == "İstatistik ve Hipotez Testleri":
    baslik("İstatistik ve Hipotez Testleri")
    st.info("Örneklem küçüktür (n = 55) ve tür listesi rastgele bir örneklem değildir; sonuçlar betimleyici niteliktedir. "
            "Küçük hücre sayıları nedeniyle ki-kare testinde permütasyon p-değeri (5000 yeniden örnekleme) kullanılmıştır.")
    tehdit_alti = veri_df[veri_df["IUCN_Kategorisi"].isin(["CR", "EN", "VU", "NT"])]
    sekme = st.tabs(["Bölge ve IUCN", "Endemizm ve tehdit şiddeti", "Tür grubu ve IUCN", "Tehdit faktörleri"])

    with sekme[0]:
        st.markdown("**H0:** IUCN kategorisi bölgeden bağımsızdır. **H1:** Bölgeler arasında kategori dağılımı farklıdır.")
        ki, p, v = permutasyon_ki_kare(tehdit_alti["Bolge"], tehdit_alti["IUCN_Kategorisi"])
        st.markdown(f"n = {len(tehdit_alti)} (CR, EN, VU, NT) | ki-kare = {ki:.2f} | permütasyon p = {p:.3f} | Cramér V = {v:.2f} | **{yorum(p)}**")
        capraz = pd.crosstab(tehdit_alti["Bolge"], tehdit_alti["IUCN_Kategorisi"]).reindex(BOLGELER).fillna(0).astype(int)
        st.dataframe(capraz)
        grafik(px.imshow(capraz, text_auto=True, aspect="auto", color_continuous_scale="Reds", title="Bölge ve IUCN kategorisi"))

    with sekme[1]:
        st.markdown("**H0:** Endemik ve endemik olmayan türlerin tehdit şiddeti (CR=4, EN=3, VU=2, NT=1, LC=0) aynıdır. **H1:** Farklıdır.")
        d = veri_df.dropna(subset=["Siddet_Puani"])
        a = d[d["Endemik"]]["Siddet_Puani"].to_numpy()
        b = d[~d["Endemik"]]["Siddet_Puani"].to_numpy()
        u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
        r = 2 * u / (len(a) * len(b)) - 1
        st.markdown(f"Endemik n = {len(a)} (ortalama {a.mean():.2f}) | Endemik değil n = {len(b)} (ortalama {b.mean():.2f}) | "
                    f"Mann-Whitney U = {u:.1f} | p = {p:.4f} | etki büyüklüğü (rank-biserial) = {r:.2f} | **{yorum(p)}**")
        grafik(px.box(d, x="Endemik_Durum", y="Siddet_Puani", points="all", hover_name="Tur_Adi", title="Endemizm ve tehdit şiddeti"))

    with sekme[2]:
        st.markdown("**H0:** IUCN kategorisi tür grubundan bağımsızdır. **H1:** Gruplar arasında fark vardır.")
        ki, p, v = permutasyon_ki_kare(tehdit_alti["Tur_Grubu"], tehdit_alti["IUCN_Kategorisi"])
        st.markdown(f"n = {len(tehdit_alti)} | ki-kare = {ki:.2f} | permütasyon p = {p:.3f} | Cramér V = {v:.2f} | **{yorum(p)}**")
        st.dataframe(pd.crosstab(tehdit_alti["Tur_Grubu"], tehdit_alti["IUCN_Kategorisi"]))

    with sekme[3]:
        uzun = veri_df.explode("Tehdit_Kategorileri").reset_index(drop=True)
        say = uzun["Tehdit_Kategorileri"].value_counts().reset_index()
        say.columns = ["Tehdit kategorisi", "Tür sayısı"]
        grafik(px.bar(say, x="Tür sayısı", y="Tehdit kategorisi", orientation="h", title="En sık görülen tehdit kategorileri"))
        isi = pd.crosstab(uzun["Tehdit_Kategorileri"], uzun["Tur_Grubu"])
        grafik(px.imshow(isi, text_auto=True, aspect="auto", color_continuous_scale="Oranges", title="Tehdit kategorisi ve tür grubu"))
        st.caption("Tehdit kategorileri tablodaki serbest metinden anahtar sözcüklerle türetilmiştir; bir tür birden fazla kategoriye girebilir.")

elif menu == "Kaynakça ve Veri İndirme":
    baslik("Kaynakça ve Veri İndirme")
    kaynak_df = pd.DataFrame([
        dict(Tur_ID=t["no"], Tur=t["ad"], Bilimsel_Ad=t["bil"], Grup=t["grup"], Kaynak=k, Baglanti=u)
        for t in TURLER for k, u in t["kaynaklar"]])
    gsec = st.selectbox("Tür grubu:", ["Tümü"] + sorted(kaynak_df["Grup"].unique()))
    tablo(kaynak_df if gsec == "Tümü" else kaynak_df[kaynak_df["Grup"] == gsec])

    st.markdown("### İndir")
    d1 = indirme_tablosu(veri_df)
    kol = st.columns(4)
    kol[0].download_button("Veri (CSV)", d1.to_csv(index=False).encode("utf-8-sig"), "tehdit_altindaki_55_tur.csv", "text/csv")
    kol[1].download_button("Veri (JSON)", d1.to_json(orient="records", force_ascii=False).encode("utf-8"), "tehdit_altindaki_55_tur.json", "application/json")
    kol[2].download_button("Kaynakça (CSV)", kaynak_df.to_csv(index=False).encode("utf-8-sig"), "kaynakca.csv", "text/csv")
    try:
        tampon = BytesIO()
        with pd.ExcelWriter(tampon, engine="openpyxl") as yazar:
            d1.to_excel(yazar, index=False, sheet_name="Turler")
            kaynak_df.to_excel(yazar, index=False, sheet_name="Kaynakca")
        kol[3].download_button("Excel", tampon.getvalue(), "tehdit_altindaki_55_tur.xlsx",
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception:
        pass
