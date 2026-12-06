# -*- coding: utf-8 -*-
"""
Türkiye'de Tehdit Altındaki 55 Tür - Coğrafi Analiz Platformu
TÜBİTAK 2204-A - Lise Öğrencileri Araştırma Projeleri Yarışması

Veri: "turkiye_tehdit_altindaki_turler_tablosu_duzenlenmis.pdf" (55 tür) + kaynaklı düzeltmeler.
Her satırın doğrulama durumu veride (Dogrulama, Dogrulama_Notu, Kaynak) tutulur.
"""
import json
import re
import warnings
from io import BytesIO

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from scipy import stats

warnings.filterwarnings("ignore")

st.set_page_config(page_title="Türkiye'de Tehdit Altındaki 55 Tür", page_icon="🌍", layout="wide")

# -*- coding: utf-8 -*-
# Doğrulama düzeyi: A = kaynak sayfası açılıp künye ve ilgili iddia kontrol edildi
#                   B = arama sonucunda kaynağın başlığı/adresi ve iddia özeti görüldü; künyenin tamamı teyit edilmedi
#                   C = kaynak adı arama özetinden/bellekten; adres ve künye bu çalışmada yeniden doğrulanmadı
# Kanıt türü: Birincil (IUCN/BirdLife/hakemli makale/resmî kurum), İkincil (Vikipedi, derleme, veri tabanı), Zayıf (basın)
BLG = "https://datazone.birdlife.org/species/factsheet/bearded-vulture-gypaetus-barbatus/details"
BLN = "https://datazone.birdlife.org/species/factsheet/egyptian-vulture-neophron-percnopterus/details"
BLA = "https://datazone.birdlife.org/species/factsheet/cinereous-vulture-aegypius-monachus/details"
CMS = "https://www.cms.int/sites/default/files/document/2026-11/Site_Network_Analysis_2026_10_21_FINAL%20posted.pdf"
CMSH = "https://www.cms.int/sites/default/files/document/2025-11/cms_cop15_doc.30.2.2_listing-proposal-striped-hyena_e_0.docx"
IUCNR = "https://www.iucn.org/sites/default/files/2022-11/raptors-mediterranean-2022_compressed.pdf"
FOR = "https://forestecosyst.springeropen.com/articles/10.1186/s40663-019-0170-6/tables/3"
WWF = "https://ecoregions.worldwildlife.org/ecoregions/pa1201"
POSTER = "https://bilimteknik.tubitak.gov.tr/sites/default/files/posterler/bilim_teknik_poster_turkiye_endemik_bitkiler_temmuz_2025.pdf"
HALK = "https://halktv.com.tr/turkiye/sadece-turkiyede-yetisiyorlar-zarar-vermenin-cezasi-35-milyon-tlye-kadar-cikiyor-1035958h"

# (no, düzeltilen/doğrulanan alan, kaynak adı, bağlantı, kanıt türü, düzey, not)
KAYNAK = [
 (1,"IUCN (VU), endemizm, iller","Amphibian Species of the World / AmphibiaWeb: Mertensiella caucasica","","İkincil","C","Bağlantı bu çalışmada yeniden doğrulanmadı."),
 (1,"Türkiye'deki iller","Nature Conservation Research (2019): New distribution data of the vulnerable Mertensiella caucasica from Gümüşhane, Turkey","","Birincil","C","Başlık arama sonucundan; künye teyit edilmedi."),
 (2,"—","Kaynak bulunamadı","","—","—","IUCN kategorisi ve Türkçe ad doğrulanamadı; PDF değeri korundu."),
 (3,"IUCN (NT), endemizm, yayılış","Amphibian & Reptile Conservation 14(3): 218–225 (2020), Vipera/Pelias barani makalesi","","Birincil","C","Yazar adı ve bağlantı teyit edilmedi."),
 (3,"Tür kaydı","Reptile Database: Vipera barani","","İkincil","C","Bağlantı yeniden doğrulanmadı."),
 (4,"—","Kaynak bulunamadı","","—","—","'Kaçkar' bağlantısı ve kategori doğrulanamadı."),
 (5,"IUCN (VU), endemizm","Plazi: Salmo abanticus Tortonese, 1954 (taksonomik işlem)","https://publication.plazi.org/GgServer/html/03F3D57FED22FF9CFD5BF9730255F95D","Birincil/İkincil","B","Künyesi ve kategori ifadesi sayfadan ayrıca teyit edilmeli."),
 (5,"Tür kaydı","FishBase: Salmo abanticus","https://fishbase.se/summary/66450","İkincil","B",""),
 (6,"IUCN (LC), yayılış","BirdLife DataZone: Sitta krueperi (tür sayfası)","","Birincil","C","Bağlantı yeniden doğrulanmadı."),
 (6,"Yayılış","BirdLife DataZone IBA: Bolkar Dağları","","Birincil","C","Bağlantı yeniden doğrulanmadı."),
 (7,"—","Kaynak bulunamadı","","—","—","IUCN kategorisinin LC olduğu düşünülüyor; kaynakla desteklenmedi."),
 (8,"—","Kaynak bulunamadı","","—","—","Kategori, yayılış ve ad doğrulanamadı."),
 (9,"IUCN (CR), yayılış, ad","Reptile Database: Montivipera wagneri","","İkincil","C","Bağlantı yeniden doğrulanmadı."),
 (9,"IUCN (CR), yayılış","Mebert, K. (2016) Reptiles & Amphibians — Montivipera wagneri makalesi (conservation.unibas.ch PDF)","","Birincil","C","Cilt/sayfa ve bağlantı teyit edilmedi. Bu makale 'Türkiye endemiği' der; diğer kaynaklarla çelişir."),
 (9,"Türkçe ad","GBIF: Montivipera wagneri ('Vagner Engereği')","","İkincil","C",""),
 (10,"IUCN (VU, 2023)","IUCN Red List 2023 değerlendirmesi, Marine Mammal Commission ve Akdeniz Koruma Vakfı sayfaları","","Birincil/İkincil","C","Bağlantılar yeniden doğrulanmadı; iucnredlist.org'dan teyit edin."),
 (11,"IUCN (EN), endemizm","UConn Genomics Institute: Abies nordmanniana ssp. equi-trojani","https://genomics.institute.uconn.edu/?p=5822","İkincil","B","IUCN değerlendirmesine atıf yapar."),
 (11,"IUCN (EN), endemizm","Vikipedi: Trojan fir (IUCN 2011 değerlendirmesine atıf)","https://www.wikipedia.org/wiki/Trojan_fir","İkincil","B","IUCN sayfasından teyit edilmeli."),
 (12,"IUCN (alt tür EN), ad","Tonay vd. (2016) ve Popov vd. (2023, Frontiers in Marine Science) — Phocoena phocoena","","Birincil","C","Künye ayrıntıları ve bağlantılar yeniden doğrulanmadı."),
 (13,"—","Kaynak bulunamadı","","—","—","IUCN kategorisi ve ad doğrulanamadı."),
 (14,"IUCN (NT)","BirdLife DataZone: Aegypius monachus","https://datazone.birdlife.org/species/factsheet/cinereous-vulture-aegypius-monachus/details","Birincil","B",""),
 (15,"Yayılış, endemizm, IUCN 2016 (NT)","Başkale, E., Sözbilen, D., Polat, F. (2017) Population ecology and distribution of Pelophylax caralitanus. Herpetozoa 29(3/4): 143–153","https://www.zobodat.at/pdf/HER_29_3_4_0143-0153.pdf","Birincil","A","Sayfa açıldı: Göller Bölgesi endemiği; IUCN 2016'ya göre NT. VU (2023) iddiası bu makaleden değil, aşağıdaki kaynaktandır."),
 (15,"IUCN (VU, 2023), tür statüsü tartışması","MDPI Animals 2023, 13(11): 1725","https://www.mdpi.com/2076-2615/13/11/1725","Birincil","B","Taksonomi tartışması için; VU kategorisi iucnredlist.org'dan teyit edilmeli."),
 (15,"Tür kaydı","Vikipedi: Pelophylax caralitanus","https://en.wikipedia.org/wiki/Pelophylax_caralitanus","İkincil","B","VU (2023) ifadesi için ikincil kaynak."),
 (16,"IUCN alt tür (EN)","Vikipedi: Persian leopard / Azerbaycan ve Türkmenistan memeli listeleri","https://www.wikipedia.org/wiki/Persian_leopard","İkincil","B","Zayıf kanıt; IUCN alt tür sayfasından teyit edilmeli."),
 (17,"Ad, yayılış (Kaş/Antalya)","Halk TV: Sadece Türkiye'de yetişen bitkiler","https://halktv.com.tr/turkiye/sadece-turkiyede-yetisiyorlar-zarar-vermenin-cezasi-35-milyon-tlye-kadar-cikiyor-1035958h","Zayıf","B","Basın kaynağı; Türkiye Bitkileri Veri Servisi'nden teyit edilmeli."),
 (18,"IUCN, endemizm, yayılış","Bülbül & Özkan (2022) ve IUCN SSC Amphibian Specialist Group değerlendirmesi — Lyciasalamandra billae","","Birincil/İkincil","C","Künye ve bağlantılar yeniden doğrulanmadı; CR/EN farkı için iucnredlist.org'a bakın."),
 (19,"Ad, kategori, yayılış","Türkiye'nin Laleleri (ResearchGate)","https://www.researchgate.net/publication/292159734_Turkiye'nin_Laleleri","İkincil","B","Metin parçası karışık göründü; teyit edilmeli."),
 (19,"Alt tür bilgisi","PMC5029141: Tulipa cinnabarina subsp. toprakii, a new subspecies from southwestern Anatolia","https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5029141/","Birincil","B",""),
 (20,"IUCN (EN), endemizm","Forest Ecosystems (2019) — Akdeniz ağaçları tablosu (Liquidambar orientalis)","https://forestecosyst.springeropen.com/articles/10.1186/s40663-019-0170-6/tables/3","Birincil","B","Tablo içeriğinin tamamı ayrıca doğrulanmalı."),
 (20,"Yayılış","WWF Ecoregions: Southeastern Europe/Anadolu ekolojik bölgesi","https://ecoregions.worldwildlife.org/ecoregions/pa1201","İkincil","B",""),
 (21,"—","Kaynak bulunamadı","","—","—","Küresel IUCN kategorisinin LC olduğu bilinir; EN iddiası doğrulanamadı."),
 (22,"IUCN (NT), endemizm","Forest Ecosystems (2019) — Akdeniz ağaçları tablosu (Phoenix theophrasti)","https://forestecosyst.springeropen.com/articles/10.1186/s40663-019-0170-6/tables/3","Birincil","B",""),
 (23,"Endemizm, yayılış, takson adı","Reptile Database / Vikipedi: Zamenis hohenackeri; EUNIS","","İkincil","C","Bağlantılar yeniden doğrulanmadı; IUCN kategorisi görülmedi."),
 (24,"IUCN (CR), endemizm","Zinenko vd. (2016) Herpetozoa 28(3/4) ve Tok vd. (2021) Forestist — Vipera anatolica","","Birincil","C","Künye ve bağlantılar yeniden doğrulanmadı."),
 (25,"Yayılış (Bolkar, Karagöl/Eğrigöl)","Kaya, U. vd. (2010) Russian Journal of Herpetology 17: 247–250 (Başkale vd. 2017 kaynakçasında geçer)","","Birincil","A","Yalnızca Başkale vd. 2017 kaynakçasında görüldü; makalenin kendisi açılmadı. CR kategorisi ve endemizm için IUCN gerekir."),
 (26,"Endemizm, IUCN 2019 (DD)","Çetintaş, Matur & Sözen (2017) Turkish Journal of Zoology — Acomys cilicicus","","Birincil","C","Künye ve bağlantı yeniden doğrulanmadı."),
 (27,"IUCN (CR), yayılış","IUCN Red List (Freyhof 2014) ve Yoğurtçuoğlu & Ekmekçi (2017) — Aphanius danfordii","","Birincil","C","Künyeler yeniden doğrulanmadı."),
 (28,"IUCN (Akdeniz alt popülasyonu LC)","IUCN: Caretta caretta (Casale & Tucker 2015) — library.dbca.wa.gov.au dosyası","https://library.dbca.wa.gov.au/FullTextFiles/072013.pdf","Birincil","B","Dosya sonucu görüldü; içeriği ayrıca açılıp teyit edilmedi."),
 (28,"Türkiye popülasyonu","Avrupa Konseyi/Bern Sözleşmesi, Türkiye raporu (Patara ve Fethiye)","https://rm.coe.int/files17e-2020-turkey-patara-and-fethiye-govt-rep/16809ce01e","Birincil","B",""),
 (29,"Endemizm","POWO (Kew): Origanum minutiflorum","https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:453319-1/general-information","İkincil","B","IUCN kategorisi içermez."),
 (29,"Yayılış","PMC13598360: Origanum minutiflorum uçucu yağ çalışması","https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13598360/","Birincil","B",""),
 (30,"IUCN (EN)","BirdLife DataZone: Neophron percnopterus","https://datazone.birdlife.org/species/factsheet/egyptian-vulture-neophron-percnopterus/details","Birincil","B",""),
 (31,"IUCN (EN)","CMS Raptors MOU site network analysis (2026)","https://www.cms.int/sites/default/files/document/2026-11/Site_Network_Analysis_2026_10_21_FINAL%20posted.pdf","Birincil","B",""),
 (32,"—","Kaynak bulunamadı","","—","—","'Hatay Semenderi' adı, kategori ve bölge doğrulanamadı; Van'da da kayıt var."),
 (33,"Endemizm, yayılış (Gölbaşı)","ODTÜ açık erişim tezi (Centaurea tchihatcheffii)","https://open.metu.edu.tr/bitstream/handle/11511/15542/index.pdf","Birincil","B","Tez künyesi sayfadan ayrıca teyit edilmeli."),
 (33,"Endemizm, kategori","TÜBİTAK Bilim Teknik: Türkiye'nin endemik bitkileri posteri (2025)","https://bilimteknik.tubitak.gov.tr/sites/default/files/posterler/bilim_teknik_poster_turkiye_endemik_bitkiler_temmuz_2025.pdf","Birincil","B",""),
 (33,"Alan","T.C. Çevre Şehircilik Bakanlığı: Gölbaşı Özel Çevre Koruma Bölgesi raporu","https://webdosya.csb.gov.tr/db/destek/icerikler/golbas-_ozel_cevre_koruma_bolges--20191128075048.pdf","Birincil","B",""),
 (34,"Endemizm, takson adı","PMC7775707: Thermopsis turcica / Vuralia","","Birincil","C","Bağlantı yeniden doğrulanmadı."),
 (35,"—","Kaynak bulunamadı","","—","—","'Pisidia' adı, kategori ve yayılış doğrulanamadı."),
 (36,"—","Kaynak bulunamadı","","—","—","'Tuz Gölü' bağlantısı doğrulanamadı."),
 (37,"IUCN (NE), endemizm, yayılış","Freyhof, Özuluğ & Saç (2017) Zootaxa — Aphanius iconii neotype; FishBase; trjfas.org","","Birincil","C","Künye ve bağlantılar yeniden doğrulanmadı."),
 (38,"—","Kaynak bulunamadı","","—","—","Alt tür ve EN kategorisi doğrulanamadı."),
 (39,"Endemizm","TÜBİTAK Bilim Teknik: Türkiye'nin endemik bitkileri posteri (2025)","https://bilimteknik.tubitak.gov.tr/sites/default/files/posterler/bilim_teknik_poster_turkiye_endemik_bitkiler_temmuz_2025.pdf","Birincil","B","IUCN kategorisi doğrulanamadı (basın CR, tablo VU)."),
 (39,"Kategori (çelişkili)","Halk TV derlemesi","https://halktv.com.tr/turkiye/sadece-turkiyede-yetisiyorlar-zarar-vermenin-cezasi-35-milyon-tlye-kadar-cikiyor-1035958h","Zayıf","B",""),
 (40,"IUCN (VU), endemizm, iller","AmphibiaWeb: Neurergus strauchii","https://amphibiaweb.org/species/4261","İkincil","B",""),
 (40,"Yayılış","Dergipark (Biological Diversity and Conservation) makalesi","https://dergipark.org.tr/en/pub/biodicon/article/761846","Birincil","B","Künye sayfadan ayrıca teyit edilmeli."),
 (40,"Tür kaydı","Vikipedi: Neurergus strauchii","https://en.wikipedia.org/wiki/Neurergus_strauchii","İkincil","B","Türkçe ad ('Anadolu Benekli Semenderi') için birincil kaynak bulunamadı (C)."),
 (41,"IUCN (EN, 2023)","BirdLife/IUCN 2023 Otis tarda değerlendirmesi ve basın özetleri","","Birincil/Zayıf","C","Bağlantılar yeniden doğrulanmadı."),
 (42,"—","Kaynak bulunamadı","","—","—","Kategori ve 'Ağrı Dağı' yayılışı doğrulanamadı."),
 (43,"IUCN (NT), endemizm","IUCN Red List (Freyhof 2014) ve FishBase — Alburnus tarichi","","Birincil","C","Bağlantılar yeniden doğrulanmadı."),
 (44,"IUCN (LC)","BirdLife DataZone IBA: Bolkar Dağları (Tetraogallus caspius)","","Birincil","C","Bağlantı yeniden doğrulanmadı."),
 (45,"IUCN (NT)","BirdLife DataZone: Gypaetus barbatus","https://datazone.birdlife.org/species/factsheet/bearded-vulture-gypaetus-barbatus/details","Birincil","B",""),
 (47,"—","Kaynak bulunamadı","","—","—","NT iddiası doğrulanamadı."),
 (48,"—","Kaynak bulunamadı","","—","—","Kategori ve yayılış doğrulanamadı."),
 (49,"IUCN (EN), yayılış","Turtles of the World (Naturalis): Rafetus euphraticus","https://turtles.linnaeus.naturalis.nl/linnaeus_ng/app/views/species/taxon.php?id=7986","İkincil","B",""),
 (49,"IUCN (EN), yayılış","Edge of Existence: Euphrates softshell turtle","https://edgeofexistence.org/species/euphrates-softshell-turtle","İkincil","B",""),
 (50,"—","Kaynak bulunamadı","","—","—","IUCN EN (2018) olarak bilinir; bu çalışmada teyit edilmedi."),
 (51,"IUCN (VU)","CMS Raptors MOU site network analysis (2026)","https://www.cms.int/sites/default/files/document/2026-11/Site_Network_Analysis_2026_10_21_FINAL%20posted.pdf","Birincil","B",""),
 (52,"IUCN (DD), yayılış","FishBase: Salmo tigridis","https://fishbase.se/summary/66235","İkincil","B",""),
 (53,"Endemizm (genel yayılış bilgisi)","Kaynak bulunamadı","","—","—","Ortadoğu ve Orta Asya'ya yayılır; bu çalışmada kaynakla doğrulanmadı."),
 (54,"IUCN (VU), yayılış","Turkish Journal of Fisheries and Aquatic Sciences makalesi (trjfas.org)","https://trjfas.org/pdf.php?id=900","Birincil","B","Yazar/yıl/cilt bilgisi bu çalışmada açılıp teyit edilmedi."),
 (55,"IUCN (NT)","CMS COP15: Çizgili sırtlanın listelenmesi önerisi (2025)","https://www.cms.int/sites/default/files/document/2025-11/cms_cop15_doc.30.2.2_listing-proposal-striped-hyena_e_0.docx","Birincil","B",""),
]

# --- 2. doğrulama turu satırları (B: arama sonucunda görüldü) ---
_YENI = [
 (2,"IUCN (LC), yayılış","Plazi: Salmo labrax Pallas 1814 — Türkiye tatlı su balıkları listesi (koruma durumu LC; Marmara ve Karadeniz havzaları)","https://tb.plazi.org/GgServer/html/C85F87D2FD24FD7128ABF924FD71FB63","Birincil","B",""),
 (2,"IUCN (Freyhof 2013)","Vikipedi: Black Sea salmon (IUCN Freyhof 2013'e atıf)","https://en.wikipedia.org/wiki/Black_Sea_salmon","İkincil","B","IUCN sayfasından teyit edilmeli."),
 (2,"Takson tartışması","FishBase: Salmo labrax (S. trutta eş türü notu)","https://www.fishbase.org/summary/48205","İkincil","B","'Karadeniz Somonu' adı için birincil kaynak bulunamadı."),
 (4,"Endemizm, yayılış, ulusal kategori","Tekin & Meriç (2013) Morphological and anatomical investigations on endemic Hyacinthella acutiloba in Turkey. Biological Diversity and Conservation 6(1)","https://dergipark.org.tr/en/download/article-file/1191416","Birincil","B","LR/cd (Ekim vd. 2000) ve Sivas-Kayseri-Malatya-Erzincan yayılışı."),
 (4,"Endemizm","POWO (Kew): Hyacinthella acutiloba","https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:897969-1","İkincil","B",""),
 (7,"IUCN (LC), alt tür durumu","Mammal Diversity Database: Rupicapra rupicapra","https://mammaldiversity.org/taxon/1006213","İkincil","B",""),
 (7,"Alt tür yayılışı ve tehdit","Wilddocu: Anatolian chamois (IUCN 2021 e.T39255A195863093'e atıf)","https://www.wilddocu.de/anatolian-chamois-rupicapra-rupicapra-asiatica/","İkincil","B","Blog niteliğinde; IUCN sayfasından teyit edilmeli."),
 (7,"Alt tür: tehlikede","Ambarlı & Ambarlı (2022) Has Endangered Anatolian Chamois a Future at Lesser Caucasus Alpine Grasslands? Asian Grassland Conference özeti","https://avesis.metu.edu.tr/yayin/3c8e2555-915d-494f-87d5-14ebf34b3261/has-endangered-anatolian-chamois-a-future-at-lesser-caucasus-alpine-grasslands","Birincil","B",""),
 (8,"Endemizm, yayılış","T.C. Tarım ve Orman Bakanlığı DKMP: Çatalca Peygamber Çiçeği (Kulindor) Tür Eylem Planı","https://www.tarimorman.gov.tr/DKMP/Belgeler/T%C3%9CR%20EYLEM%20PLANI/Centaure%20hermanni%20(Kulindor).pdf","Birincil","B","Eylem planı tam metni açılıp kategori kontrol edilmeli."),
 (8,"Ulusal kategori (EN), endemizm","Autecological characteristics of Centaurea hermannii (Marmara Üniv.; ResearchGate)","https://www.researchgate.net/publication/269931674_Autecological_characteristics_of_Centaurea_hermannii_F_Herm_an_endemic_species_from_Turkey","Birincil","B","Türkiye Kırmızı Veri Kitabı (Ekim vd. 2000) atfı."),
 (8,"Kategori (eski IUCN 2.3: EN)","Vikipedi: Centaurea hermannii (TR/EN)","https://tr.wikipedia.org/wiki/Centaurea_hermannii","İkincil","B",""),
 (13,"IUCN (LC), yayılış","Vikipedi: Galanthus plicatus (IUCN 2011 e.T164900A5937021'e atıf)","https://en.wikipedia.org/wiki/Galanthus_plicatus","İkincil","B","IUCN sayfasından teyit edilmeli."),
 (21,"Yayılış, ulusal durum","Ünal, Y. vd. (2022) Modeling habitat suitability and utilization of the last surviving populations of fallow deer. Journal of Forestry Research","https://link.springer.com/article/10.1007/s11676-021-01391-z","Birincil","B","Düzlerçamı'na kısıtlı doğal popülasyon."),
 (21,"IUCN (LC), ulusal CR","Küre Ansiklopedi: Fallow deer (Dama dama)","https://kureansiklopedi.com/tr/detay/fallow-deer-dama-dama-539d4","İkincil","B","Ulusal CR ifadesi için ikincil kaynak."),
 (21,"Yeniden salım (Dilek Yarımadası)","Durmuş, M. (2019) ODTÜ doktora tezi: Dilek Yarımadası Milli Parkı alageyik popülasyonu","https://open.metu.edu.tr/bitstream/handle/11511/28020/index.pdf","Birincil","B",""),
 (32,"IUCN (NT), Türkiye'deki iller","Candan, K. (2022) Distribution range expansion of Salamandra infraimmaculata. Amphibian & Reptile Conservation 16(1): 136–147 (e307)","https://amphibian-reptile-conservation.org/pdfs/Volume/Vol_16_no_1/ARC_16_1_%5BGeneral_Section%5D_136-147_e307.pdf","Birincil","B","Yazar adı DergiPark atfından alındı; makale açılıp doğrulanmadı."),
 (32,"IUCN (NT)","Kurnaz, M. (2022) Predicted current and future distribution of Salamandra infraimmaculata in Turkey. Journal of Wildlife and Biodiversity 6(4): 82–96","https://zenodo.org/records/7067459/files/82-96%20Muamer%20research%20articlde.pdf","Birincil","B",""),
 (38,"Endemik alt tür, IUCN alt tür (EN)","PMC11109821: Anatolian and Cyprian mouflon popülasyon genomiği","https://pmc.ncbi.nlm.nih.gov/articles/PMC11109821/","Birincil","B","IUCN: Michel & Ghoddousi 2020'ye atıf."),
 (38,"Yayılış (Konya Bozdağ)","Özdirek, L. (2009) ODTÜ yüksek lisans tezi: Anadolu yaban koyunu (Ovis gmelinii anatolica)","https://open.metu.edu.tr/bitstream/handle/11511/18923/index.pdf","Birincil","B","Tez, eski VU kategorisini belirtir."),
 (46,"Endemizm, IUCN (LC), EN önerisi","Akman, B. vd. (2016) Van Kertenkelesi Darevskia sapphirina'nın Bazı Ekolojik Özellikleri. ADYÜTAYAM 4(1): 20–32","https://dergipark.org.tr/en/pub/adyutayam/article/906397","Birincil","B",""),
 (46,"IUCN (LC)","Vikispecies/Vikipedi: Darevskia sapphirina (Kaska vd. 2009 IUCN'e atıf)","https://species.wikimedia.org/wiki/Darevskia_sapphirina","İkincil","B",""),
 (47,"IUCN (LC), endemik değil","BirdLife DataZone: Larus armenicus (2021: LC; 2015-16: NT)","https://datazone.birdlife.org/species/factsheet/armenian-gull-larus-armenicus/details","Birincil","B",""),
 (47,"Türkçe ad","Birds of the World (HBW): Armenian Gull ('Van Gölü Martısı')","https://hbw.com/species/armenian-gull-larus-armenicus","İkincil","B",""),
 (50,"Kategori belirsizliği","Cambridge University Press (Oryx): Northern bald ibis göç yaşam oranı makalesi (eski CR ifadesi)","https://www.cambridge.org/core/product/B3EB58EF4F8D377E5236CA0E4A8AAA3F","Birincil","B","Güncel kategori doğrulanamadı."),
 (53,"IUCN (LC), yayılış","Vikipedi: Macrovipera lebetinus (IUCN 2021 e.T157295A750117'ye atıf)","https://en.wikipedia.org/wiki/Macrovipera_lebetinus","İkincil","B","IUCN sayfasından teyit edilmeli."),
 (53,"Türkiye yayılışı","Coşkun, Y. & Coşkun, M. (2011) New locality records of Macrovipera lebetina obtusa in central Anatolia. C.Ü. Fen Fakültesi Fen Bilimleri Dergisi 32(2)","https://dergipark.org.tr/en/download/article-file/48830","Birincil","B",""),
]
_degisen = {k[0] for k in _YENI}
KAYNAK = sorted([k for k in KAYNAK if not (k[0] in _degisen and k[5] == "—")] + _YENI, key=lambda k: k[0])




# (No, Tür Adı, Bilimsel Adı, Bölge, IUCN, Endemik, Tehdit) -- PDF'ten AYNEN
PDF = [(1, 'Kafkas Semenderi', 'Mertensiella caucasica', 'Karadeniz', 'EN', 'Hayır', 'HES ve dere yatağı tahribatı; amfibi biyoindikatörü'),
 (2, 'Karadeniz Somonu', 'Salmo labrax', 'Karadeniz', 'EN', 'Hayır', 'Akarsu kirliliği, aşırı avlanma ve bentler'),
 (3, 'Kuzey Anadolu Engereği', 'Vipera barani', 'Karadeniz', 'EN', 'Hayır', 'Biyokaçakçılık ve orman tabanı mikro-habitat kaybı'),
 (4, 'Kaçkar Sümbülü', 'Hyacinthella acutiloba', 'Karadeniz', 'VU', 'Hayır', 'Alpin çayırların tahribi ve aşırı otlatma'),
 (5, 'Abant Alası', 'Salmo abanticus', 'Karadeniz', 'VU', 'Hayır', 'Abant Gölü mikro-havzasında ötrofikasyon ve kirlilik'),
 (6, 'Doğu Karadeniz Sıvacısı', 'Sitta krueperi', 'Karadeniz', 'NT', 'Hayır', 'Yaşlı ibreli ormanlara bağımlı kuş türü'),
 (7, 'Çengel Boynuzlu Dağ Keçisi', 'Rupicapra rupicapra', 'Karadeniz', 'NT', 'Evet', 'Kaçak avcılık ve yüksek dağ habitat bölünmesi'),
 (8, 'Çatalca Peygamber Çiçeği', 'Centaurea hermannii', 'Marmara', 'CR', 'Hayır', 'İstanbul-Çatalca hattında kentsel genişleme ve otoyollar'),
 (9, 'Sakarya Engereği', 'Vipera wagneri', 'Marmara', 'CR', 'Hayır', 'Vadi tabanlarında taş ocakları ve yasa dışı toplama'),
 (10, 'Akdeniz Foku', 'Monachus monachus', 'Marmara', 'EN', 'Evet', 'Kıyı mağaralarının kaybı, deniz kirliliği ve ağ kazaları'),
 (11, 'Kazdağı Göknarı', 'Abies nordmanniana subsp. equi-trojani', 'Marmara', 'EN', 'Hayır', 'Kazdağı relikt orman ekosistemi, yangın ve kuraklık'),
 (12, 'Marmara Yunusu', 'Phocoena phocoena', 'Marmara', 'VU', 'Evet', 'Yoğun denizel trafik ve ağlara kazara yakalanma'),
 (13, 'İstanbul Kardeleni', 'Galanthus plicatus', 'Marmara', 'VU', 'Evet', 'Ticarî soğan sökümü ve ormanlık alan tahribatı'),
 (14, 'Kara Akbaba', 'Aegypius monachus', 'Marmara', 'NT', 'Evet', 'Zehirli et yemleme ve yaşlı çam ormanlarının kesimi'),
 (15, 'Türk Su Kurbağası', 'Pelophylax caralitanus', 'Marmara', 'NT', 'Hayır', 'Göller Bölgesi/Marmara sulak alan kurutulması ve kirlilik'),
 (16, 'Anadolu Parsı', 'Panthera pardus tulliana', 'Ege', 'CR', 'Evet', 'Tepe yırtıcı; biyolojik koridor kopukluğu ve kaçak av'),
 (17, 'Likya Orkidesi', 'Ophrys lyciensis', 'Ege', 'CR', 'Hayır', 'Salep amaçlı aşırı yumru toplama ve makilik tahribatı'),
 (18, 'Likya Semenderi', 'Lyciasalamandra billae', 'Ege', 'CR', 'Hayır', 'Karstik dar habitat, orman yangınları ve turizm'),
 (19, 'Milas Lalesi', 'Tulipa cinnabarina', 'Ege', 'CR', 'Hayır', 'Tarla/zeytinlik açma ve kontrolsüz soğan toplama'),
 (20, 'Sığla Ağacı', 'Liquidambar orientalis', 'Ege', 'EN', 'Hayır', 'Taşkın taban suyu çekilmesi ve tarımsal drenaj'),
 (21, 'Alageyik', 'Dama dama', 'Ege', 'EN', 'Evet', 'Genetik darboğaz, kaçak avlanma ve alan daralması'),
 (22, 'Datça Hurması', 'Phoenix theophrasti', 'Ege', 'NT', 'Hayır', 'Kıyı kanyonlarında sınırlı yayılış ve yangın riski'),
 (23, 'Büyük Menderes Yılanı', 'Elaphe hohenackeri', 'Ege', 'VU', 'Evet', 'Vadi habitatı parçalanması ve insan baskısı'),
 (24, 'Anadolu Engereği', 'Vipera anatolica', 'Akdeniz', 'CR', 'Hayır', 'Çok dar karstik yayılış (Kohu Dağı), aşırı otlatma ve kaçakçılık'),
 (25, 'Toros Kurbağası', 'Rana holtzi', 'Akdeniz', 'CR', 'Hayır', 'Bolkar buzul göllerine istilacı balık salınımı ve turizm'),
 (26, 'Anadolu Dikenli Faresi', 'Acomys cilicicus', 'Akdeniz', 'CR', 'Hayır', 'Çukurova sahil bandında yapılaşma ve tarım açma'),
 (27, 'Göksu Deltası Balığı', 'Aphanius danfordii', 'Akdeniz', 'CR', 'Hayır', 'Kıyı lagünlerinde kuraklık, aşırı tuzlanma ve kirlilik'),
 (28, 'Caretta Caretta', 'Caretta caretta', 'Akdeniz', 'EN', 'Hayır', 'Yuvalama kumsallarında insan kullanımı ve yapay ışık'),
 (29, 'Silifke Kekiği', 'Origanum minutiflorum', 'Akdeniz', 'EN', 'Hayır', 'Ticari aşırı toplama ve taş ocakları tahribatı'),
 (30, 'Küçük Akbaba', 'Neophron percnopterus', 'Akdeniz', 'EN', 'Evet', 'Zehirli karkaslar ve enerji hatlarına çarpma'),
 (31, 'Bozkır Kartalı', 'Aquila nipalensis', 'Akdeniz', 'EN', 'Evet', 'Açık mera dönüşümü ve enerji nakil hatları'),
 (32, 'Hatay Semenderi', 'Salamandra infraimmaculata', 'Akdeniz', 'VU', 'Hayır', 'Nemli vadi tabanlarının kuruması ve kirlilik'),
 (33, 'Yanardöner Çiçeği', 'Centaurea tchihatcheffii', 'İç Anadolu', 'CR', 'Hayır', 'Ankara Gölbaşı havzasında konutlaşma ve herbisitler'),
 (34, 'Eber Sarısı', 'Thermopsis turcica', 'İç Anadolu', 'CR', 'Hayır', 'Eber-Akşehir gölleri kuraklığı; bataklık drenajı'),
 (35, 'Pisidia Çan Çiçeği', 'Campanula iconia', 'İç Anadolu', 'CR', 'Hayır', 'Taş ocakları ve yol genişletme çalışmaları'),
 (36, 'Tuz Gölü Fare Otu', 'Nonea persica', 'İç Anadolu', 'CR', 'Hayır', 'Tuzcul bozkırların sürülmesi ve yeraltı suyu çöküşü'),
 (37, 'Konya Dişli Sazancığı', 'Aphanius iconii', 'İç Anadolu', 'CR', 'Hayır', 'Kapalı havza göl/kaynak sularının kuruması ve drenaj'),
 (38, 'Anadolu Yabani Koyunu', 'Ovis gmelinii anatolica', 'İç Anadolu', 'EN', 'Hayır', 'Bozdağ üretme sahasında genetik darboğaz ve çit baskısı'),
 (39, 'Ankara Çiğdemi', 'Crocus ancyrensis', 'İç Anadolu', 'VU', 'Hayır', 'Kentsel yerleşim ve doğal mera dönüşümü'),
 (40, 'İç Anadolu Semenderi', 'Neurergus strauchii', 'İç Anadolu', 'VU', 'Hayır', 'Temiz pınarların borulara alınması ve kuraklık'),
 (41, 'Toy', 'Otis tarda', 'İç Anadolu', 'VU', 'Evet', 'Geniş bozkır habitat parçalanması ve tarımsal biçerdöverler'),
 (42, 'Ağrı Dağı Sümbülü', 'Bellevalia chionophila', 'Doğu Anadolu', 'CR', 'Hayır', 'Volkanik taşlık zeminlerde aşırı otlatma ve erozyon'),
 (43, 'Van Gölü İnci Kefali', 'Alburnus tarichi', 'Doğu Anadolu', 'EN', 'Hayır', 'Üreme göçünde kaçak avlanma ve dere bentleri'),
 (44, 'Kafkas Kekliği', 'Tetraogallus caspius', 'Doğu Anadolu', 'VU', 'Evet', 'Alpin dağlık kuşakta iklim krizi ve kaçak av'),
 (45, 'Sakallı Akbaba', 'Gypaetus barbatus', 'Doğu Anadolu', 'NT', 'Evet', 'Zehirlenme ve sarp kayalık kanyon rahatsızlıkları'),
 (46, 'Van Kertenkelesi', 'Darevskia sapphirina', 'Doğu Anadolu', 'NT', 'Hayır', 'Taşlık volkanik zeminlerin bozulması ve taş toplama'),
 (47, 'Van Gölü Martısı', 'Larus armenicus', 'Doğu Anadolu', 'NT', 'Hayır', 'Adalardaki üreme alanlarında su seviyesi değişimi'),
 (48, 'Harran Sümbülü', 'Bellevalia harranensis', 'Güneydoğu Anadolu', 'CR', 'Hayır', 'Yoğun sulu tarım, aşırı gübreleme ve drenaj'),
 (49, 'Fırat Kaplumbağası', 'Rafetus euphraticus', 'Güneydoğu Anadolu', 'EN', 'Hayır', 'Barajlar sebebiyle yuvalama kumsallarının batması'),
 (50, 'Kelaynak', 'Geronticus eremita', 'Güneydoğu Anadolu', 'EN', 'Evet', 'Tarım ilaçları (pestisitler) ve istasyon bağımlılığı'),
 (51, 'Şah Kartal', 'Aquila heliaca', 'Güneydoğu Anadolu', 'VU', 'Evet', 'Yaşlı yuvalama ağaçlarının kaybı ve tarım zehirleri'),
 (52, 'Mezopotamya Alabalığı', 'Salmo tigridis', 'Güneydoğu Anadolu', 'VU', 'Hayır', 'Dicle kollarında bentler ve su sıcaklığının yükselmesi'),
 (53, 'Mezopotamya Engereği', 'Macrovipera lebetina', 'Güneydoğu Anadolu', 'VU', 'Evet', 'Vadi habitatı değişimi ve korku kaynaklı itlaf'),
 (54, 'Güneydoğu Anadolu Sazanı', 'Barbus esocinus', 'Güneydoğu Anadolu', 'VU', 'Evet', 'Fırat-Dicle havzasında baraj bariyerleri ve aşırı avlanma'),
 (55, 'Çizgili Sırtlan', 'Hyaena hyaena', 'Güneydoğu Anadolu', 'NT', 'Evet', 'İkincil zehirlenme, mağara tahribatı ve kaçak av')]

GRUP = {1: 'Amfibi',
 2: 'Balık',
 3: 'Sürüngen',
 4: 'Bitki',
 5: 'Balık',
 6: 'Kuş',
 7: 'Memeli',
 8: 'Bitki',
 9: 'Sürüngen',
 10: 'Memeli',
 11: 'Bitki',
 12: 'Memeli',
 13: 'Bitki',
 14: 'Kuş',
 15: 'Amfibi',
 16: 'Memeli',
 17: 'Bitki',
 18: 'Amfibi',
 19: 'Bitki',
 20: 'Bitki',
 21: 'Memeli',
 22: 'Bitki',
 23: 'Sürüngen',
 24: 'Sürüngen',
 25: 'Amfibi',
 26: 'Memeli',
 27: 'Balık',
 28: 'Sürüngen',
 29: 'Bitki',
 30: 'Kuş',
 31: 'Kuş',
 32: 'Amfibi',
 33: 'Bitki',
 34: 'Bitki',
 35: 'Bitki',
 36: 'Bitki',
 37: 'Balık',
 38: 'Memeli',
 39: 'Bitki',
 40: 'Amfibi',
 41: 'Kuş',
 42: 'Bitki',
 43: 'Balık',
 44: 'Kuş',
 45: 'Kuş',
 46: 'Sürüngen',
 47: 'Kuş',
 48: 'Bitki',
 49: 'Sürüngen',
 50: 'Kuş',
 51: 'Kuş',
 52: 'Balık',
 53: 'Sürüngen',
 54: 'Balık',
 55: 'Memeli'}

# Yaklaşık yayılış illeri (il düzeyi; harita noktası il merkezidir)
ILLER = {1: ['Artvin', 'Rize', 'Trabzon', 'Giresun', 'Ordu', 'Gümüşhane', 'Bayburt', 'Kars'],
 2: ['Trabzon', 'Rize'],
 3: ['Sakarya', 'Bursa', 'İstanbul'],
 4: ['Artvin', 'Rize'],
 5: ['Bolu'],
 6: ['Antalya', 'Muğla', 'İzmir', 'Mersin', 'Hatay', 'Artvin'],
 7: ['Rize', 'Artvin', 'Trabzon'],
 8: ['İstanbul', 'Kırklareli'],
 9: ['Kars'],
 10: ['Çanakkale', 'Balıkesir', 'İzmir', 'Muğla'],
 11: ['Çanakkale', 'Balıkesir', 'Bursa'],
 12: ['Samsun', 'Sinop', 'Zonguldak'],
 13: ['İstanbul', 'Kırklareli'],
 14: ['Balıkesir', 'Bursa'],
 15: ['Konya', 'Isparta', 'Denizli', 'Afyon'],
 16: ['Muğla', 'Aydın'],
 17: ['Antalya'],
 18: ['Antalya'],
 19: ['Karaman'],
 20: ['Muğla', 'Aydın'],
 21: ['Aydın', 'Muğla'],
 22: ['Muğla'],
 23: ['Ağrı', 'Van'],
 24: ['Antalya'],
 25: ['Niğde', 'Mersin'],
 26: ['Mersin'],
 27: ['Kayseri'],
 28: ['Antalya', 'Muğla', 'Mersin', 'Adana', 'Hatay'],
 29: ['Isparta', 'Antalya'],
 30: ['Hatay', 'Kahramanmaraş'],
 31: ['Hatay'],
 32: ['Hatay', 'Gaziantep'],
 33: ['Ankara'],
 34: ['Afyon', 'Konya'],
 35: ['Konya'],
 36: ['Konya', 'Aksaray'],
 37: ['Isparta', 'Konya'],
 38: ['Konya'],
 39: ['Ankara'],
 40: ['Elazığ', 'Malatya', 'Bingöl', 'Bitlis', 'Van', 'Siirt', 'Batman', 'Diyarbakır', 'Adıyaman'],
 41: ['Konya', 'Aksaray'],
 42: ['Ağrı'],
 43: ['Van', 'Bitlis'],
 44: ['Ağrı', 'Van'],
 45: ['Erzurum', 'Kars'],
 46: ['Van'],
 47: ['Van'],
 48: ['Şanlıurfa'],
 49: ['Şanlıurfa', 'Adıyaman'],
 50: ['Şanlıurfa'],
 51: ['Şanlıurfa', 'Mardin'],
 52: ['Diyarbakır', 'Siirt'],
 53: ['Mardin', 'Şanlıurfa', 'Siirt'],
 54: ['Diyarbakır', 'Batman', 'Şanlıurfa'],
 55: ['Mardin', 'Şanlıurfa']}

K = "Kaynaklı"
B = "Bilgi tabanlı"

# no -> (alanlar, durum, açıklama, kaynak)
DUZELTME = {1: ({'endemik': False, 'iucn': 'VU'},
     'Kaynaklı',
     "IUCN 2009: VU (EN değil). Yalnızca Gürcistan ve KD Türkiye'de yaşar; Türkiye'ye endemik değil. Türkiye illeri: Ordu, Giresun, Rize, Trabzon, Artvin, Kars, Bayburt, Gümüşhane.",
     'Amphibian Species of the World; AmphibiaWeb (IUCN VU); Kurnaz & Kutrup 2019, Nat. Conserv. Res. 4(1); Erdoğan Üniv. Bd/Bsal çalışması 2021'),
 3: ({'endemik': True, 'iucn': 'NT'},
     'Kaynaklı',
     'IUCN: NT (EN değil). Türkiye endemiği; KB ve KD Anadolu kıyı kuşağında bilinir (tip yeri Adapazarı yakınları; kayıtlar Bursa, İstanbul).',
     'Gül 2020, Amphib. Reptile Conserv. 14(3): 218–225; Avcı vd. 2021, Iğdır Üniv. Fen Bil. Enst. Derg. 11(3)'),
 5: ({'endemik': True},
     'Kaynaklı',
     "Abant Gölü (Bolu) endemiği; IUCN VU doğru. Bazı yazarlar S. trutta'nın sinonimi sayar (Kalaycı vd. 2018).",
     'Çiçek vd. 2023, Turk. J. Zool. 47(6): 324–468; FishBase'),
 6: ({'bolge': 'Akdeniz', 'endemik': False, 'iucn': 'LC'},
     'Kaynaklı',
     "IUCN LC. Türkiye'de yayılışı Antalya, Muğla, İzmir, Bolkar ve Amanos dağları gibi güney/batı çam ormanlarıdır; endemik değil. 'Doğu Karadeniz Sıvacısı' standart ad değildir.",
     'BirdLife DataZone (Sitta krueperi); EUNIS'),
 7: ({'endemik': False}, 'Bilgi tabanlı', "Dağ keçisi türü Avrupa ve Kafkasya'da yaygındır; Türkiye'ye endemik değil.", 'Genel yayılış bilgisi'),
 9: ({'ad': 'Vagner Engereği', 'bil': 'Montivipera wagneri', 'bolge': 'Doğu Anadolu', 'endemik': False, 'iucn': 'CR'},
     'Kaynaklı',
     "Doğu Türkiye'de (Kars, Aras Vadisi) yaşar; IUCN CR. Endemizm kaynaklar arasında çelişkilidir: Mebert 2016 'Türkiye endemiği' der, Reptile Database/Vikipedi tip yerini KB İran (Urmiye Gölü) "
     "gösterir. Sakarya'da kaydı yoktur.",
     'Mebert 2016, Reptiles & Amphibians 23(1); Reptile Database; GBIF (Vagner Engereği)'),
 10: ({'endemik': False, 'iucn': 'VU'},
      'Kaynaklı',
      "IUCN küresel kategori 2023'te VU (Doğu Akdeniz alt popülasyonu EN). Endemik değil. Ana popülasyonlar Ege-Akdeniz kıyılarındadır; tablodaki 'Marmara' bölgesi teyit edilmelidir.",
      'IUCN 2023; Marine Mammal Commission; Akdeniz Koruma Vakfı'),
 11: ({'endemik': True},
      'Kaynaklı',
      "IUCN 2011: EN. KB Türkiye'ye (Kazdağı, Uludağ ve Marmara güneyi dağları) endemik.",
      'Knees & Gardner 2011 (IUCN); Hrivnák vd. 2017, Ecol. Evol. 7; Uludağ-Kazdağı floristik çalışmalar'),
 12: ({'ad': 'Karadeniz Muturu', 'bil': 'Phocoena phocoena relicta', 'bolge': 'Karadeniz', 'endemik': False, 'iucn': 'EN'},
      'Kaynaklı',
      "'Marmara Yunusu' standart ad değildir; tür Mutur'dur. Tür düzeyi LC, Karadeniz alt türü (relicta) EN. Marmara popülasyonu ayrı yönetim birimi önerisi olarak tartışılır.",
      'Tonay vd. 2016; Popov vd. 2023, Front. Mar. Sci.; IUCN'),
 13: ({'endemik': False}, 'Bilgi tabanlı', 'Galanthus plicatus Türkiye dışında da (Kırım, Balkanlar) bulunur.', 'Genel yayılış bilgisi'),
 14: ({'endemik': False}, 'Kaynaklı', "IUCN: NT doğru; Avrasya'da çok geniş yayılışlı.", 'BirdLife DataZone (Aegypius monachus, 2018 NT C1)'),
 15: ({'ad': 'Beyşehir Kurbağası', 'bolge': 'Akdeniz', 'endemik': True, 'iucn': 'VU'},
      'Kaynaklı',
      "Göller Bölgesi endemiği. IUCN: 2009'da NT, 2023 değerlendirmesinde VU. Tür statüsü tartışmalıdır (P. bedriagae'nin sinonimi olabilir). 'Türk Su Kurbağası' adı kaynaklarda yoktur.",
      'Kirag vd. 2022, Amphib. Reptile Conserv. 16(1); Baskale vd. 2017, Herpetozoa 29; Animals 2023, 13(11):1725; IUCN 2023'),
 16: ({'endemik': False, 'iucn': 'EN'},
      'Bilgi tabanlı',
      "Alt tür (P. p. tulliana/saxicolor) için IUCN EN gösterilir; PDF'teki CR yerel/ulusal değerlendirme olabilir. Alt tür Ortadoğu'ya yayılır, endemik değil.",
      'IUCN alt tür listeleri (Azerbaycan/Türkmenistan fauna listeleri); Stein vd. 2020 (IUCN, Panthera pardus)'),
 17: ({'bil': 'Ophrys lycia', 'bolge': 'Akdeniz'},
      'Bilgi tabanlı',
      'Bilimsel ad kaynaklarda Ophrys lycia olarak geçer; Kaş (Antalya) çevresinde yetişir. IUCN kategorisi doğrulanmadı.',
      "Halk TV endemik bitkiler derlemesi (zayıf kaynak; Türkiye Bitkileri Veri Servisi'ni kontrol edin)"),
 18: ({'bolge': 'Akdeniz', 'endemik': True, 'iucn': 'EN'},
      'Kaynaklı',
      "Türkiye endemiği, yayılışı Antalya ili. IUCN: 2017'de CR, 2023 değerlendirmesinde EN olarak görünüyor; iucnredlist.org'dan teyit edin.",
      'Bülbül & Özkan 2022; IUCN SSC ASG 2023; AmphibiaWeb'),
 19: ({'ad': 'Karaman Lalesi', 'bolge': 'İç Anadolu', 'endemik': True, 'iucn': 'CR'},
      'Bilgi tabanlı',
      "T. cinnabarina Türkiye endemiği, IUCN CR, Toroslarda dar alanda (Karaman); 'Milas Lalesi' adı kaynaklarda yok. Güneybatı Anadolu'da subsp. toprakii bulunur.",
      "Türkiye'nin Laleleri (ResearchGate); Tulipa cinnabarina subsp. toprakii, PMC5029141"),
 21: ({'endemik': False}, 'Bilgi tabanlı', 'Alageyik Akdeniz havzasına yayılır; Türkiye endemiği değil.', 'Genel yayılış bilgisi'),
 23: ({'bil': 'Zamenis hohenackeri (syn. Elaphe hohenackeri)', 'bolge': 'Doğu Anadolu', 'endemik': False},
      'Kaynaklı',
      "Geniş yayılışlı (Ermenistan, Azerbaycan, Gürcistan, İran, Irak, Suriye, Türkiye vb.); endemik değil. Türkiye kayıtları Ağrı/Van gibi Doğu Anadolu'dadır; 'Büyük Menderes Yılanı' adı ve VU "
      'kategorisi doğrulanamadı.',
      'Reptile Database / IUCN 2009 (Hraoui-Bloquet vd.); Mulder 2019, Amphib. Reptile Conserv. 13(1); Yıldız vd. 2021, JoTT'),
 24: ({'endemik': True}, 'Kaynaklı', "Batı Toroslar'da (Antalya) yaşayan, Türkiye'ye endemik tür; IUCN CR.", 'Zinenko vd. 2016, Herpetozoa 28; Reptile Database; Tok vd. 2021, Forestist'),
 25: ({'endemik': True}, 'Kaynaklı', "Bolkar Dağları'na endemik; IUCN CR. Bazı yazarlar R. macrocnemis ile eş tür sayar.", 'Herpetozoa 24; Daily Sabah/AA 2022; IUCN'),
 26: ({'endemik': True, 'iucn': 'DD'},
      'Kaynaklı',
      "Türkiye'ye endemik (Silifke–Erdemli, Mersin). IUCN 2019: DD (taksonomik belirsizlik); Çetintaş vd. 2017 CR önermiştir. Tehdit metni 'Çukurova' yerine Silifke–Erdemli kıyı şeridi olmalıdır.",
      'Çetintaş, Matur & Sözen 2017, Turk J Zool 41; IUCN 2019 (Gerrie & Kennerley); Wilson vd. 2017'),
 27: ({'ad': 'Sultan Sazlığı Dişli Sazancığı', 'bolge': 'İç Anadolu', 'endemik': True},
      'Kaynaklı',
      'A. danfordii Kızılırmak/Sultan Sazlığı (Kayseri) endemiğidir, IUCN CR; Göksu Deltası ile ilgisi yoktur. Türkçe ad teyit edilmelidir.',
      'Freyhof 2014 (IUCN); Çiçek & Sungur, Sultan Sazlığı ihtiyofaunası; Yoğurtçuoğlu & Ekmekçi 2017'),
 28: ({'iucn': 'LC'},
      'Kaynaklı',
      "Küresel IUCN: VU (2015). Türkiye'deki yuvalayan popülasyon Akdeniz alt popülasyonudur ve IUCN'de LC (EN'den düşürüldü).",
      'Casale & Tucker 2015 (IUCN); T.C. Tarım ve Orman Bakanlığı 2020, Bern Sözleşmesi raporu T-PVS/Files(2020)17'),
 29: ({'endemik': True},
      'Kaynaklı',
      "Türkiye endemiği (Güney/GB Türkiye, 'toga kekik'/'dağ kekiği'). 'Silifke Kekiği' adı ve IUCN kategorisi doğrulanamadı.",
      'POWO (Kew); Giresun Üniv. çalışması, PMC13598360'),
 30: ({'endemik': False}, 'Kaynaklı', "IUCN: EN doğru (2021); Avrupa-Asya-Afrika'da yayılır.", 'BirdLife DataZone (Neophron percnopterus); CMS 2026'),
 31: ({'endemik': False}, 'Kaynaklı', 'IUCN: EN doğru; geniş yayılışlı.', 'CMS Raptors MOU site network analysis 2026; IUCN'),
 33: ({'endemik': True},
      'Kaynaklı',
      "Dünyada yalnızca Ankara-Gölbaşı'nda doğal olarak yetişen Türkiye endemiği; IUCN CR.",
      'ODTÜ tez (Çakaroğulları 2005; Ergüner Baytok 2008); ÇŞB Gölbaşı ÖÇKB raporu; TÜBİTAK Bilim Teknik endemik bitkiler posteri 2025'),
 34: ({'bil': 'Vuralia turcica (syn. Thermopsis turcica)', 'endemik': True},
      'Kaynaklı',
      "Türkiye endemiği; Eber ve Akşehir gölleri çevresinde. 2014 moleküler çalışmalarıyla Vuralia cinsine alındı. Afyonkarahisar idari olarak Ege Bölgesi'ndedir.",
      'PMC7775707 (Thermopsis turcica); Halk TV/TÜBİVES derlemesi'),
 37: ({'bolge': 'Akdeniz', 'endemik': True, 'iucn': 'NE'},
      'Kaynaklı',
      "A. iconii Eğirdir ve Kovada gölleri (Isparta) endemiğidir; IUCN'de değerlendirilmemiş (NE). CR iddiası kaynakla desteklenmiyor.",
      'Freyhof, Özuluğ & Saç 2017, Zootaxa; FishBase; Yoğurtçuoğlu & Ekmekçi 2017'),
 39: ({'endemik': True},
      'Kaynaklı',
      "Türkiye endemik bitkileri listelerinde yer alır. IUCN kategorisi kaynaklarda çelişkilidir (basın CR, tablo VU); iucnredlist.org'dan teyit edin.",
      'TÜBİTAK Bilim Teknik endemik bitkiler posteri 2025; Halk TV derlemesi (zayıf kaynak)'),
 40: ({'ad': 'Anadolu Benekli Semenderi', 'bolge': 'Doğu Anadolu', 'endemik': True},
      'Kaynaklı',
      "IUCN 2009: VU doğru. Türkiye endemiği; Doğu/Güneydoğu Anadolu'da (Malatya'dan Van'a). 'İç Anadolu Semenderi' adı kaynaklarda yok.",
      'AmphibiaWeb; IUCN 2009 (Papenfuss vd.); Yıldız vd. 2018, Biol. Divers. Conserv. 11(1): 120–124'),
 41: ({'endemik': False, 'iucn': 'EN'}, 'Kaynaklı', "IUCN 2023 güncellemesinde VU'dan EN'e yükseltildi; Avrasya'da yaygın, endemik değil.", 'BirdLife/IUCN 2023 (GBIF threatStatus)'),
 43: ({'endemik': True, 'iucn': 'NT'}, 'Kaynaklı', "IUCN kategorisi NT (EN'den düşürüldü); Van Gölü havzasına endemik.", 'Freyhof 2014 (IUCN); FishBase; Şen vd. 2018'),
 44: ({'endemik': False, 'iucn': 'LC'}, 'Kaynaklı', "BirdLife IBA kaydında güncel IUCN kategorisi LC; Kafkasya-İran-Türkiye'de yaşar (endemik değil).", 'BirdLife DataZone IBA: Bolkar Mountains'),
 45: ({'endemik': False}, 'Kaynaklı', "IUCN: NT doğru (2014'ten beri); geniş yayılışlı.", 'BirdLife DataZone (Gypaetus barbatus)'),
 50: ({'endemik': False}, 'Bilgi tabanlı', "Fas ve Suriye'de de bulunur; endemik değil.", 'Genel yayılış bilgisi'),
 51: ({'endemik': False}, 'Kaynaklı', "IUCN: VU doğru; Avrasya'da yayılır.", 'CMS Raptors MOU site network analysis 2026; IUCN'),
 52: ({'endemik': True, 'iucn': 'DD'},
      'Kaynaklı',
      "IUCN: DD (2013). Dağılım FishBase'e göre Türkiye'deki Dicle havzasıdır; VU iddiası desteklenmiyor.",
      'FishBase (S. tigridis); Turan, Kottelat & Bektaş 2011, Zootaxa 2993'),
 53: ({'endemik': False}, 'Bilgi tabanlı', "Ortadoğu ve Orta Asya'da yaygındır; endemik değil.", 'Genel yayılış bilgisi'),
 54: ({'endemik': False}, 'Kaynaklı', "IUCN: VU doğru (Luciobarbus esocinus); Dicle-Fırat havzası, Irak ve Suriye'de de bulunur.", 'Kaya vd. 2016, Turk. J. Fish. Aquat. Sci. 16: 545–562'),
 55: ({'endemik': False}, 'Kaynaklı', "IUCN küresel: NT doğru (Akdeniz bölgesinde VU); Afrika-Asya'da yayılır.", 'CMS COP15 listing proposal (striped hyena) 2025; IUCN 2020')}

# Değişiklik gerektirmeyen, kaynakla doğrulanan kayıtlar
DOGRULANDI = {20: ('IUCN: EN (A2c) ve Türkiye endemiği değil (Rodos adasında da var) — tablo doğru.', 'Forest Ecosystems 2019 (Mediterranean trees, Tablo 3); WWF Ecoregions'),
 22: ("IUCN: NT; asıl popülasyonları Girit'te; Türkiye endemiği değil — tablo doğru.", 'Forest Ecosystems 2019 (Tablo 3); WWF Ecoregions'),
 24: ("Batı Toroslar endemiği, IUCN CR — tablo 'endemik: Hayır' demişti, düzeltildi.", 'Zinenko vd. 2016; Tok vd. 2021'),
 25: ('Bolkar Dağları endemiği, IUCN CR — tablo doğru; tür statüsü tartışmalı (R. macrocnemis).', 'Herpetozoa 24; Daily Sabah/AA 2022; IUCN'),
 49: ("IUCN: EN ve Dicle-Fırat havzasında Türkiye, Suriye, Irak, İran'da yaşar — tablo doğru.", 'Turtles of the World (Rafetus euphraticus); Edge of Existence')}

# Şüpheli ama kanıtlanamadığı için DEĞİŞTİRİLMEYEN / doğrulanamayan kayıtlar
SUPHELI = {2: 'Salmo labrax Karadeniz-Marmara havzası türüdür; IUCN kategorisi ve Türkçe adı doğrulanamadı.',
 4: "Hyacinthella acutiloba için 'Kaçkar' bağlantısı ve kategori doğrulanamadı.",
 7: 'IUCN küresel kategorisinin LC olduğu düşünülüyor (NT iddiası kaynakla desteklenmedi); doğrulanamadı. Alt tür Anadolu dağ keçisi R. r. asiatica.',
 8: 'Centaurea hermannii için kategori, yayılış ve ad doğrulanamadı.',
 13: "Galanthus plicatus IUCN kategorisi ve 'İstanbul Kardeleni' adı doğrulanamadı.",
 21: 'Dama dama küresel IUCN kategorisi LC olarak bilinir; EN iddiası doğrulanamadı (ulusal değerlendirme olabilir).',
 32: "S. infraimmaculata Van (Çatak) gibi Doğu/Güneydoğu Anadolu'da da kayıtlıdır; 'Hatay Semenderi' adı, kategori ve bölge doğrulanamadı.",
 35: "Campanula iconia için 'Pisidia' adı, kategori ve yayılış doğrulanamadı.",
 36: "Nonea persica ve 'Tuz Gölü' bağlantısı doğrulanamadı.",
 38: 'Geçerli yazım Ovis gmelini olabilir; alt tür anatolica ve EN kategorisi doğrulanamadı.',
 42: "Bellevalia chionophila için kategori ve 'Ağrı Dağı' yayılışı doğrulanamadı.",
 46: 'Ad ve Van kaydı Akman vd. 2015 başlığıyla uyumlu; IUCN kategorisi doğrulanamadı.',
 47: "Larus armenicus kategorisi (NT iddiası) doğrulanamadı; yayılışı Van Gölü, Ermenistan ve Gürcistan'ı kapsar.",
 48: 'Bellevalia harranensis kategorisi ve yayılışı doğrulanamadı.',
 50: 'IUCN EN (2018) olarak bilinir; bu çalışmada kaynakla teyit edilmedi. Endemik değil.'}


# --- 2. doğrulama turu: kaynaklı güncellemeler ---
def _duz(no, alan, aciklama, iller=None, durum=K):
    DUZELTME[no] = (alan, durum, aciklama, "")
    if iller:
        ILLER[no] = iller
    SUPHELI.pop(no, None)

_duz(2, {"iucn": "LC", "endemik": False},
     "IUCN (Freyhof 2013): LC (EN değil). Marmara ve Karadeniz havzalarında yaşar; Türkiye'ye endemik değil (bazı kaynaklar çelişkili). FishBase, Kalaycı vd. 2018'e göre S. trutta ile eş tür sayar.")
_duz(4, {"ad": "Sivri Sümbül", "bolge": "İç Anadolu", "iucn": "NE", "endemik": True},
     "Türkiye endemiği; Sivas, Kayseri, Malatya, Erzincan'da bilinir (Karadeniz/Kaçkar'da değil). Ulusal kategori LR/cd (Ekim vd. 2000); IUCN küresel değerlendirmesi bulunamadı. 'Kaçkar Sümbülü' adı kaynaklarda yok.",
     ["Sivas", "Kayseri", "Malatya", "Erzincan"])
_duz(7, {"iucn": "LC", "endemik": False},
     "Tür düzeyinde IUCN 2021: LC. Alt tür R. r. asiatica Türkiye ve Gürcistan'da yaşar (endemik değil) ve araştırmacılarca 'tehlikede' olarak nitelenir; IUCN alt tür değerlendirmesi bulunamadı.")
_duz(8, {"iucn": "EN", "endemik": True},
     "Türkiye endemiği (Çatalca Yarımadası/Ömerli havzası; bazı kaynaklar Bulgaristan'ı da sayar). Ulusal Kırmızı Veri Kitabı (Ekim vd. 2000) ve eski IUCN 2.3: EN. CR iddiası kaynakla desteklenmedi.",
     ["İstanbul"])
_duz(13, {"iucn": "LC", "endemik": False},
     "IUCN 2011: LC. Doğu Avrupa'dan Kafkasya'ya yayılır; alt tür byzantinus yalnızca KB Türkiye'de bulunur. 'İstanbul Kardeleni' adı doğrulanamadı.")
_duz(21, {"bolge": "Akdeniz", "iucn": "LC", "endemik": False},
     "Küresel IUCN: LC. Türkiye'nin doğal popülasyonu yalnızca Düzlerçamı'nda (Antalya) bulunur ve ulusal ölçekte CR sayılır; Aydın (Dilek Yarımadası) popülasyonu 2011-12'de yeniden salınmıştır.",
     ["Antalya"])
_duz(32, {"iucn": "NT"},
     "IUCN 2009 ve güncel kaynaklar: NT (VU değil). Türkiye'de Hatay, Adana, Mersin, Malatya, Bitlis, Erzincan, Van'da kayıtlıdır; 'Hatay Semenderi' yalnızca alt tür infraimmaculata için geçerlidir.",
     ["Hatay", "Adana", "Mersin", "Malatya", "Bitlis", "Erzincan"])
_duz(38, {"endemik": True},
     "Anadolu Yabani Koyunu (alt tür), Konya Bozdağ'a endemiktir. IUCN alt tür: EN (Michel & Ghoddousi 2020); tür düzeyinde NT (2024); eski bir tez VU der.")
_duz(46, {"iucn": "LC", "endemik": True},
     "Türkiye endemiği (Van Gölü kuzeyi); IUCN 2009: LC. Akman vd. 2016 EN B2b(i) olması gerektiğini önermiştir.",
     ["Van", "Ağrı"])
_duz(47, {"iucn": "LC", "endemik": False},
     "BirdLife 2021: LC (2015-16'da NT idi). Gürcistan, Ermenistan, Türkiye ve İran'da ürer; endemik değil.",
     ["Van"])
_duz(53, {"iucn": "LC", "endemik": False},
     "IUCN 2021: LC (VU değil). Kuzey Afrika'dan Keşmir'e geniş yayılışlıdır; Türkiye'de güney, güneydoğu ve doğu bölgelerde bulunur.")
SUPHELI[50] = "IUCN kategorisi (EN/CR) güncel olarak doğrulanamadı; bir 2014 makalesi CR der."

def uret():
    satirlar, rapor = [], []
    for (no, ad, bil, bolge, iucn, endemik, tehdit) in PDF:
        r = dict(Tur_ID=no, Tur_Adi=ad, Bilimsel_Adi=bil, Tur_Grubu=GRUP[no], Bolge=bolge, IUCN_Kategorisi=iucn,
                 Endemik=(endemik == "Evet"), Tehdit_Metni=tehdit, Iller=", ".join(ILLER[no]),
                 Dogrulama="Doğrulanmadı", Dogrulama_Notu=SUPHELI.get(no, ""), Kaynak="")
        kay = [k for k in KAYNAK if k[0] == no and k[5] != "—"]
        r["Kaynak"] = " | ".join(f"{k[2]} [{k[5]}]" for k in kay) or "Kaynak bulunamadı"
        orijinal = dict(ad=ad, bil=bil, bolge=bolge, iucn=iucn, endemik=(endemik == "Evet"))
        if no in DUZELTME:
            alan, durum, aciklama, kaynak = DUZELTME[no]
            harita = dict(ad="Tur_Adi", bil="Bilimsel_Adi", bolge="Bolge", iucn="IUCN_Kategorisi", endemik="Endemik")
            for k, v in alan.items():
                r[harita[k]] = v
            r["Dogrulama"] = "Düzeltildi (kaynaklı)" if durum == K else "Düzeltildi (kaynak teyidi önerilir)"
            r["Dogrulama_Notu"] = aciklama
            if no in SUPHELI:
                r["Dogrulama_Notu"] += " | Doğrulanamayan kısım: " + SUPHELI[no]
            for k, v in alan.items():
                if orijinal[k] != v:
                    rapor.append(dict(Tur_ID=no, Alan=harita[k], PDF_Degeri=orijinal[k], Duzeltilmis_Deger=v,
                                      Durum=r["Dogrulama"], Aciklama=aciklama, Kaynak=kaynak))
        elif no in DOGRULANDI:
            r["Dogrulama"] = "Doğrulandı (kaynaklı)"
            r["Dogrulama_Notu"] = DOGRULANDI[no][0]
        satirlar.append(r)
    return satirlar, rapor


IL_KOORD = {
    'Adana': (37.0, 35.3213),
    'Adıyaman': (37.764, 38.276),
    'Afyon': (38.751, 30.539),
    'Aksaray': (38.369, 34.029),
    'Amasya': (40.65, 35.833),
    'Ankara': (39.933, 32.85),
    'Antalya': (36.887, 30.703),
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


# -----------------------------------------------------------------------------
# SABİTLER
# -----------------------------------------------------------------------------
IUCN_RENK = {"CR": "#F85149", "EN": "#F0883E", "VU": "#D29922", "NT": "#3FB950", "LC": "#58A6FF", "DD": "#8B949E", "NE": "#6E7681"}
IUCN_AD = {"CR": "Kritik Tehlike (CR)", "EN": "Tehlikede (EN)", "VU": "Hassas (VU)", "NT": "Tehdide Yakın (NT)",
           "LC": "Asgari Endişe (LC)", "DD": "Yetersiz Veri (DD)", "NE": "Değerlendirilmedi (NE)"}
IUCN_SIRA = ["CR", "EN", "VU", "NT", "LC", "DD", "NE"]
BOLGELER = ["Karadeniz", "Marmara", "Ege", "Akdeniz", "İç Anadolu", "Doğu Anadolu", "Güneydoğu Anadolu"]
HARITA_ALTLIKLARI = {
    "Koyu (CARTO Dark Matter)": "carto-darkmatter",
    "Açık (CARTO Positron)": "carto-positron",
    "Sokak (OpenStreetMap)": "open-street-map",
    "Boş zemin (ağ engeli varsa)": "white-bg",
}

st.markdown("""
<style>
.baslik{font-size:2.1rem;font-weight:800;margin-bottom:.2rem}
.alt{color:#8b949e;margin-bottom:1rem}
.kutu{border:1px solid rgba(128,128,128,.35);border-radius:12px;padding:14px 18px;margin:8px 0}
.rozet{display:inline-block;padding:2px 12px;border-radius:20px;font-weight:700;color:#000}
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# HARİTA YARDIMCILARI
# -----------------------------------------------------------------------------
def _cakisanlari_ayir(df):
    """Aynı koordinattaki noktalar üst üste binmesin diye küçük bir halka etrafında dağıtır."""
    d = df.copy()
    grup = d.groupby(["Enlem", "Boylam"])
    sira = grup.cumcount().to_numpy()
    boyut = grup["Enlem"].transform("size").to_numpy()
    aci = 2 * np.pi * sira / np.maximum(boyut, 1)
    yaricap = np.where(boyut > 1, 0.07, 0.0)
    d["Enlem"] = d["Enlem"].to_numpy() + yaricap * np.sin(aci)
    d["Boylam"] = d["Boylam"].to_numpy() + yaricap * np.cos(aci) * 1.3
    return d


def scatter_harita(df, **kw):
    """plotly >= 5.24: MapLibre tabanlı scatter_map; eski sürümde scatter_mapbox."""
    df = _cakisanlari_ayir(df)
    kw.setdefault("opacity", 0.9)
    fn = getattr(px, "scatter_map", None) or px.scatter_mapbox
    return fn(df, **kw)


def harita_stil(fig):
    stil = HARITA_ALTLIKLARI.get(st.session_state.get("harita_altlik", "Koyu (CARTO Dark Matter)"), "carto-darkmatter")
    kenar = dict(margin=dict(r=0, t=40, l=0, b=0))
    if hasattr(px, "scatter_map"):
        fig.update_layout(map_style=stil, **kenar)
    else:
        fig.update_layout(mapbox_style=stil, **kenar)


def il_noktalari(df):
    """Her tür-il çifti için bir harita noktası (il merkezi) üretir."""
    satir = []
    for _, r in df.iterrows():
        for il in r["Iller"].split(", "):
            enlem, boylam = IL_KOORD[il]
            satir.append(dict(Tur_ID=r["Tur_ID"], Tur_Adi=r["Tur_Adi"], Bilimsel_Adi=r["Bilimsel_Adi"], Il=il,
                              Bolge=r["Bolge"], IUCN_Kategorisi=r["IUCN_Kategorisi"], Tur_Grubu=r["Tur_Grubu"],
                              Endemik=r["Endemik_Durum"], Enlem=enlem, Boylam=boylam))
    return pd.DataFrame(satir)


# -----------------------------------------------------------------------------
# VERİ
# -----------------------------------------------------------------------------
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


def tehdit_kategorileri(metin):
    sonuc = [ad for ad, kural in TEHDIT_KURALLARI if re.search(kural, metin, re.IGNORECASE)]
    return sonuc or ["Diğer"]


@st.cache_data
def veri_yukle():
    satirlar, rapor = uret()
    df = pd.DataFrame(satirlar)
    df["Tehdit_Kategorileri"] = df["Tehdit_Metni"].apply(tehdit_kategorileri)
    df["Tehdit_Sayisi"] = df["Tehdit_Kategorileri"].apply(len)
    df["Siddet_Puani"] = df["IUCN_Kategorisi"].map({"CR": 4, "EN": 3, "VU": 2, "NT": 1, "LC": 0})
    df["Endemik_Durum"] = np.where(df["Endemik"], "Endemik", "Endemik değil")
    return df, pd.DataFrame(rapor)


veri_df, duzeltme_df = veri_yukle()


def indirilebilir(df):
    d = df.copy()
    d["Tehdit_Kategorileri"] = d["Tehdit_Kategorileri"].apply(lambda x: "; ".join(x))
    return d


# -----------------------------------------------------------------------------
# İSTATİSTİK YARDIMCILARI
# -----------------------------------------------------------------------------
def permutasyon_ki_kare(a, b, n=5000, seed=42):
    """Küçük örneklemde güvenilir: ki-kare istatistiğinin permütasyon p-değeri ve Cramér V."""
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


# -----------------------------------------------------------------------------
# SIDEBAR
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🌍 Tehdit Altındaki 55 Tür")
    menu_secimi = st.radio("Lütfen Bir Modül Seçin:", [
        "🏠 Ana Sayfa ve Veri Özeti",
        "🗺️ Bölgesel CBS Analizi",
        "📍 Tür Dağılım Haritası",
        "🎬 Canlı Animasyon Galerisi",
        "🔬 İstatistik ve Hipotez Testleri",
        "🧾 Veri Doğrulama, Kaynakça ve İndirme",
    ])
    st.markdown("---")
    st.markdown("### 🗺️ Harita Altlığı")
    st.selectbox("Altlık:", list(HARITA_ALTLIKLARI.keys()), key="harita_altlik",
                 help="Harita boş görünüyorsa 'Sokak (OpenStreetMap)' veya 'Boş zemin' seçin; bazı ağlar CARTO sunucusunu engelleyebilir.")
    st.markdown("---")
    st.caption("TÜBİTAK 2204-A - Lise Öğrencileri Araştırma Projeleri Yarışması")

# -----------------------------------------------------------------------------
# 1) ANA SAYFA
# -----------------------------------------------------------------------------
if menu_secimi == "🏠 Ana Sayfa ve Veri Özeti":
    st.markdown('<div class="baslik">🌍 Türkiye\'de Tehdit Altındaki Türler</div>', unsafe_allow_html=True)
    st.markdown('<div class="alt">7 coğrafi bölgeden 55 tür • IUCN kategorileri • tehdit faktörleri • CBS haritaları</div>', unsafe_allow_html=True)

    c = st.columns(6)
    c[0].metric("Toplam tür", len(veri_df))
    for k, kol in zip(["CR", "EN", "VU"], c[1:4]):
        kol.metric(IUCN_AD[k], int((veri_df["IUCN_Kategorisi"] == k).sum()))
    c[4].metric("Endemik", int(veri_df["Endemik"].sum()))
    c[5].metric("Bölge", veri_df["Bolge"].nunique())

    sayilar = veri_df["Dogrulama"].value_counts()
    st.warning(
        f"**Veri doğruluğu:** {int(sayilar.get('Düzeltildi (kaynaklı)', 0))} kayıt kaynaklarla düzeltildi, "
        f"{int(sayilar.get('Doğrulandı (kaynaklı)', 0))} kayıt kaynakla doğrulandı (değişiklik gerekmedi), "
        f"{int(sayilar.get('Düzeltildi (kaynak teyidi önerilir)', 0))} kayıt genel bilgiyle düzeltildi (teyit önerilir), "
        f"{int(sayilar.get('Doğrulanmadı', 0))} kayıt tablodaki haliyle bırakıldı ve doğrulanamadı. "
        "Ayrıntı için '🧾 Veri Doğrulama' modülüne bakın.")

    sol, sag = st.columns(2)
    with sol:
        sayim = veri_df["IUCN_Kategorisi"].value_counts().reindex(IUCN_SIRA).dropna().reset_index()
        sayim.columns = ["IUCN", "Tür Sayısı"]
        fig = px.bar(sayim, x="IUCN", y="Tür Sayısı", color="IUCN", color_discrete_map=IUCN_RENK, text="Tür Sayısı",
                     title="IUCN kategorilerine göre tür sayısı")
        st.plotly_chart(fig, use_container_width=True)
    with sag:
        ct = veri_df.groupby(["Tur_Grubu", "IUCN_Kategorisi"]).size().reset_index(name="Tür Sayısı")
        fig = px.bar(ct, x="Tur_Grubu", y="Tür Sayısı", color="IUCN_Kategorisi", color_discrete_map=IUCN_RENK,
                     category_orders={"IUCN_Kategorisi": IUCN_SIRA}, title="Tür grubuna göre IUCN dağılımı")
        st.plotly_chart(fig, use_container_width=True)

    fig = px.sunburst(veri_df, path=["Bolge", "Tur_Grubu", "IUCN_Kategorisi"], title="Bölge → Tür grubu → IUCN (güneş patlaması)", height=560)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### 📋 Tür tablosu")
    f1, f2, f3 = st.columns(3)
    sb = f1.multiselect("Bölge", BOLGELER, default=BOLGELER)
    si = f2.multiselect("IUCN", IUCN_SIRA, default=IUCN_SIRA)
    sg = f3.multiselect("Tür grubu", sorted(veri_df["Tur_Grubu"].unique()), default=sorted(veri_df["Tur_Grubu"].unique()))
    sec = veri_df[veri_df["Bolge"].isin(sb) & veri_df["IUCN_Kategorisi"].isin(si) & veri_df["Tur_Grubu"].isin(sg)]
    st.dataframe(indirilebilir(sec)[["Tur_ID", "Tur_Adi", "Bilimsel_Adi", "Tur_Grubu", "Bolge", "IUCN_Kategorisi", "Endemik_Durum",
                                     "Tehdit_Metni", "Dogrulama"]], use_container_width=True, hide_index=True)

# -----------------------------------------------------------------------------
# 2) BÖLGESEL CBS
# -----------------------------------------------------------------------------
elif menu_secimi == "🗺️ Bölgesel CBS Analizi":
    st.markdown('<div class="baslik">🗺️ Bölgesel CBS Analizi</div>', unsafe_allow_html=True)
    secim = st.selectbox("Bölge:", ["Tüm Türkiye"] + BOLGELER)
    alt = veri_df if secim == "Tüm Türkiye" else veri_df[veri_df["Bolge"] == secim]
    st.caption("Noktalar tür-il çiftlerini gösterir ve il merkezine konumlandırılmıştır (tam yayılış alanı değildir).")

    nokta = il_noktalari(alt)
    fig = scatter_harita(nokta, lat="Enlem", lon="Boylam", color="IUCN_Kategorisi", color_discrete_map=IUCN_RENK,
                         category_orders={"IUCN_Kategorisi": IUCN_SIRA}, hover_name="Tur_Adi",
                         hover_data={"Bilimsel_Adi": True, "Il": True, "Bolge": True, "Tur_Grubu": True, "Enlem": False, "Boylam": False},
                         zoom=4.6 if secim == "Tüm Türkiye" else 5.6, height=620,
                         center={"lat": float(nokta["Enlem"].mean()), "lon": float(nokta["Boylam"].mean())},
                         title=f"{secim}: {len(alt)} tür, {len(nokta)} tür-il kaydı")
    fig.update_traces(marker=dict(size=15))
    harita_stil(fig)
    st.plotly_chart(fig, use_container_width=True)

    sol, sag = st.columns(2)
    with sol:
        bz = veri_df.groupby(["Bolge", "IUCN_Kategorisi"]).size().reset_index(name="Tür Sayısı")
        fig = px.bar(bz, x="Bolge", y="Tür Sayısı", color="IUCN_Kategorisi", color_discrete_map=IUCN_RENK,
                     category_orders={"Bolge": BOLGELER, "IUCN_Kategorisi": IUCN_SIRA}, title="Bölgelere göre IUCN dağılımı")
        st.plotly_chart(fig, use_container_width=True)
    with sag:
        isi = pd.crosstab(veri_df["Bolge"], veri_df["Tur_Grubu"]).reindex(BOLGELER)
        fig = px.imshow(isi, text_auto=True, aspect="auto", color_continuous_scale="YlOrRd", title="Bölge × tür grubu (tür sayısı)")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown(f"### 🐾 {secim} türleri")
    for _, t in alt.sort_values("IUCN_Kategorisi", key=lambda s: s.map({k: i for i, k in enumerate(IUCN_SIRA)})).iterrows():
        with st.expander(f"{t['IUCN_Kategorisi']} • {t['Tur_Adi']} ({t['Bilimsel_Adi']})"):
            st.markdown(f"**Grup:** {t['Tur_Grubu']} • **Bölge:** {t['Bolge']} • **İller (yaklaşık):** {t['Iller']} • **{t['Endemik_Durum']}**")
            st.markdown(f"**Tehdit:** {t['Tehdit_Metni']}")
            st.caption(f"Doğrulama: {t['Dogrulama']}" + (f" — {t['Dogrulama_Notu']}" if t["Dogrulama_Notu"] else ""))

# -----------------------------------------------------------------------------
# 3) TÜR DAĞILIM HARİTASI
# -----------------------------------------------------------------------------
elif menu_secimi == "📍 Tür Dağılım Haritası":
    st.markdown('<div class="baslik">📍 Tür Dağılım Haritası</div>', unsafe_allow_html=True)
    etiketler = {f"{r.Tur_Adi} ({r.Bilimsel_Adi})": r.Tur_ID for r in veri_df.itertuples()}
    secilen = st.selectbox("Bir tür seçin:", sorted(etiketler))
    t = veri_df[veri_df["Tur_ID"] == etiketler[secilen]].iloc[0]
    renk = IUCN_RENK[t["IUCN_Kategorisi"]]

    sol, sag = st.columns([1, 2])
    with sol:
        st.markdown(f"<span class='rozet' style='background:{renk}'>{IUCN_AD[t['IUCN_Kategorisi']]}</span>", unsafe_allow_html=True)
        st.markdown(f"## {t['Tur_Adi']}")
        st.markdown(f"*{t['Bilimsel_Adi']}*")
        st.markdown(f"**Grup:** {t['Tur_Grubu']}  \n**Bölge:** {t['Bolge']}  \n**İller (yaklaşık):** {t['Iller']}  \n**{t['Endemik_Durum']}**")
        st.markdown(f"**Tehdit:** {t['Tehdit_Metni']}")
        st.markdown("**Tehdit kategorileri:** " + ", ".join(t["Tehdit_Kategorileri"]))
        st.info(f"Doğrulama: **{t['Dogrulama']}**" + (f"\n\n{t['Dogrulama_Notu']}" if t["Dogrulama_Notu"] else ""))
        if t["Kaynak"]:
            st.caption("Kaynak: " + t["Kaynak"])
    with sag:
        nokta = il_noktalari(veri_df[veri_df["Tur_ID"] == t["Tur_ID"]])
        aralik = max(nokta["Enlem"].max() - nokta["Enlem"].min(), (nokta["Boylam"].max() - nokta["Boylam"].min()) * 0.8)
        zoom = 8.0 if aralik < 0.5 else 6.8 if aralik < 2 else 6.0 if aralik < 4 else 5.3
        fig = scatter_harita(nokta, lat="Enlem", lon="Boylam", hover_name="Il", color_discrete_sequence=[renk], zoom=zoom, height=560,
                             center={"lat": float(nokta["Enlem"].mean()), "lon": float(nokta["Boylam"].mean())},
                             title=f"{t['Tur_Adi']}: {', '.join(nokta['Il'])}")
        fig.update_traces(marker=dict(size=20))
        harita_stil(fig)
        st.plotly_chart(fig, use_container_width=True)

# -----------------------------------------------------------------------------
# 4) CANLI ANİMASYON GALERİSİ
# -----------------------------------------------------------------------------
elif menu_secimi == "🎬 Canlı Animasyon Galerisi":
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
#fb{position:absolute;inset:0;display:none;align-items:center;justify-content:center;flex-direction:column;gap:14px;font-size:9rem;opacity:.9}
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
.kon button{background:rgba(255,255,255,.1);border:0;color:#fff;width:38px;height:38px;border-radius:50%;font-size:1rem;cursor:pointer;transition:.2s}
.kon button:hover{background:#58a6ff;transform:scale(1.1)}
.kon select,.kon label{background:rgba(255,255,255,.1);color:#fff;border:0;border-radius:8px;padding:6px 8px;font-size:.78rem}
.kon select option{color:#000}
.kon label{display:flex;gap:5px;align-items:center;cursor:pointer}
#yuk{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:#05080c;z-index:9;font-size:1rem;color:#9fb0c0;transition:opacity .8s}
</style></head><body>
<div id="app">
 <div id="yuk">🌿 Fotoğraflar Vikipedi'den yükleniyor…</div>
 <div class="bg" id="bgA"></div><div class="bg" id="bgB"></div>
 <div class="ph" id="phA"></div><div class="ph" id="phB"></div>
 <div id="fb"><span id="fbe">🦎</span><small>Bu tür için Vikipedi'de fotoğraf bulunamadı</small></div>
 <div class="vig"></div>
 <div class="sayac" id="say"></div>
 <div class="skala" id="skala"></div>
 <div class="info" id="info"></div>
 <div class="kon">
  <button id="geri" title="Önceki (←)">⏮</button><button id="oyn" title="Oynat/Durdur (Boşluk)">⏸</button><button id="ileri" title="Sonraki (→)">⏭</button>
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
const EMO={"Memeli":"🐾","Kuş":"🦅","Sürüngen":"🐍","Amfibi":"🐸","Balık":"🐟","Bitki":"🌿","Bitki (Deniz)":"🌊"};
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
    $("fb").style.display="flex";$("fbe").textContent=EMO[t.grup]||"🌍";
  }
  katman=yeni;
  $("info").innerHTML=`
   <div class="rozet"><i></i>${t.iucn} · ${IUCN_AD[t.iucn]||""}</div>
   <h1>${harfler(t.ad)}</h1>
   <div class="lat">${esc(t.bil)}</div>
   ${f.en?`<div class="en">İngilizce ad: ${esc(f.en)}${f.tr&&f.tr!==t.ad?` · Vikipedi (TR) başlığı: ${esc(f.tr)}`:""}</div>`:""}
   <div class="meta"><b>${EMO[t.grup]||""} ${esc(t.grup)}</b><b>📍 ${esc(t.bolge)}</b><b>🗺️ ${esc(t.iller)}</b>${t.endemik?"<b>⭐ Endemik</b>":""}</div>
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
$("oyn").onclick=()=>{oynat=!oynat;$("oyn").textContent=oynat?"⏸":"▶";if(oynat&&!basla)basla=performance.now()};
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
    st.markdown('<div class="baslik">🎬 Canlı Animasyon Galerisi</div>', unsafe_allow_html=True)
    st.caption("Fotoğraflar tarayıcınızda, bilimsel ad üzerinden Vikipedi/Wikimedia Commons'tan canlı çekilir (internet gerekir). "
               "Kontroller: ⏮ ⏯ ⏭, ← → ve Boşluk tuşları.")
    kayit = [{"ad": r["Tur_Adi"], "bil": r["Bilimsel_Adi"], "grup": r["Tur_Grubu"], "iucn": r["IUCN_Kategorisi"],
              "bolge": r["Bolge"], "iller": r["Iller"], "endemik": bool(r["Endemik"])} for _, r in veri_df.iterrows()]
    html = ANIM_HTML.replace("__DATA__", json.dumps(kayit, ensure_ascii=False).replace("</", "<\\/"))
    components.html(html, height=740, scrolling=False)

# -----------------------------------------------------------------------------
# 5) İSTATİSTİK VE HİPOTEZ TESTLERİ
# -----------------------------------------------------------------------------
elif menu_secimi == "🔬 İstatistik ve Hipotez Testleri":
    st.markdown('<div class="baslik">🔬 İstatistik ve Hipotez Testleri</div>', unsafe_allow_html=True)
    st.info("Örneklem küçüktür (n = 55) ve tür listesi rastgele örneklem değil, derlenmiş bir listedir. Sonuçlar bu liste için "
            "**betimleyici/keşfedici** niteliktedir; Türkiye'nin tüm türlerine genelleme yapılamaz. Küçük hücre sayıları nedeniyle "
            "ki-kare testinde permütasyon p-değeri (5000 yeniden örnekleme) kullanılmıştır.")
    tehdit_alti = veri_df[veri_df["IUCN_Kategorisi"].isin(["CR", "EN", "VU", "NT"])]
    sekme = st.tabs(["H1 Bölge × IUCN", "H2 Endemizm × tehdit şiddeti", "H3 Tür grubu × IUCN", "Tehdit faktörleri"])

    with sekme[0]:
        st.markdown("**H₀:** IUCN kategorisi bölgeden bağımsızdır. **H₁:** Bölgeler arasında kategori dağılımı farklıdır.")
        ki, p, v = permutasyon_ki_kare(tehdit_alti["Bolge"], tehdit_alti["IUCN_Kategorisi"])
        st.markdown(f"n = {len(tehdit_alti)} (CR/EN/VU/NT) • χ² = {ki:.2f} • permütasyon p = {p:.3f} • Cramér V = {v:.2f} → **{yorum(p)}**")
        tablo = pd.crosstab(tehdit_alti["Bolge"], tehdit_alti["IUCN_Kategorisi"]).reindex(BOLGELER).fillna(0).astype(int)
        st.dataframe(tablo, use_container_width=True)
        st.plotly_chart(px.imshow(tablo, text_auto=True, aspect="auto", color_continuous_scale="Reds", title="Bölge × IUCN"), use_container_width=True)

    with sekme[1]:
        st.markdown("**H₀:** Endemik ve endemik olmayan türlerin tehdit şiddeti (CR=4, EN=3, VU=2, NT=1, LC=0) aynıdır. **H₁:** Farklıdır.")
        d = veri_df.dropna(subset=["Siddet_Puani"])
        a = d[d["Endemik"]]["Siddet_Puani"].to_numpy()
        b = d[~d["Endemik"]]["Siddet_Puani"].to_numpy()
        u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
        r = 1 - 2 * u / (len(a) * len(b))
        st.markdown(f"Endemik n = {len(a)} (ort. {a.mean():.2f}) • Endemik değil n = {len(b)} (ort. {b.mean():.2f}) • "
                    f"Mann–Whitney U = {u:.1f}, p = {p:.4f} • etki büyüklüğü (rank-biserial) = {r:.2f} → **{yorum(p)}**")
        st.plotly_chart(px.box(d, x="Endemik_Durum", y="Siddet_Puani", points="all", hover_name="Tur_Adi",
                               title="Endemizm ve tehdit şiddeti"), use_container_width=True)
        st.caption("Not: 'Endemik' sütunu bu sürümde düzeltilmiştir (bkz. Veri Doğrulama); sonuçlar düzeltmelere duyarlıdır.")

    with sekme[2]:
        st.markdown("**H₀:** IUCN kategorisi tür grubundan bağımsızdır. **H₁:** Gruplar arasında fark vardır.")
        ki, p, v = permutasyon_ki_kare(tehdit_alti["Tur_Grubu"], tehdit_alti["IUCN_Kategorisi"])
        st.markdown(f"n = {len(tehdit_alti)} • χ² = {ki:.2f} • permütasyon p = {p:.3f} • Cramér V = {v:.2f} → **{yorum(p)}**")
        tablo = pd.crosstab(tehdit_alti["Tur_Grubu"], tehdit_alti["IUCN_Kategorisi"])
        st.dataframe(tablo, use_container_width=True)

    with sekme[3]:
        uzun = veri_df.explode("Tehdit_Kategorileri").reset_index(drop=True)
        say = uzun["Tehdit_Kategorileri"].value_counts().reset_index()
        say.columns = ["Tehdit kategorisi", "Tür sayısı"]
        st.plotly_chart(px.bar(say, x="Tür sayısı", y="Tehdit kategorisi", orientation="h", title="En sık görülen tehdit kategorileri"),
                        use_container_width=True)
        isi = pd.crosstab(uzun["Tehdit_Kategorileri"], uzun["Tur_Grubu"])
        st.plotly_chart(px.imshow(isi, text_auto=True, aspect="auto", color_continuous_scale="Oranges", title="Tehdit kategorisi × tür grubu"),
                        use_container_width=True)
        st.caption("Tehdit kategorileri, PDF'teki serbest metinden anahtar sözcüklerle otomatik türetilmiştir; her satır birden fazla kategoriye girebilir.")

# -----------------------------------------------------------------------------
# 6) DOĞRULAMA, KAYNAKÇA, İNDİRME
# -----------------------------------------------------------------------------
elif menu_secimi == "🧾 Veri Doğrulama, Kaynakça ve İndirme":
    st.markdown('<div class="baslik">🧾 Veri Doğrulama, Kaynakça ve İndirme</div>', unsafe_allow_html=True)
    st.markdown("Bu modül, PDF tablosundaki değerlerin hangi kaynakla değiştirildiğini ve hangilerinin henüz doğrulanmadığını gösterir.")
    st.dataframe(veri_df["Dogrulama"].value_counts().rename_axis("Durum").reset_index(name="Kayıt"), use_container_width=True, hide_index=True)

    st.markdown("### 🔧 PDF → düzeltilmiş değerler")
    st.dataframe(duzeltme_df, use_container_width=True, hide_index=True)

    st.markdown("### ⚠️ Şüpheli ama kanıtlanamadığı için değiştirilmeyen kayıtlar")
    sup = veri_df[(veri_df["Dogrulama"] == "Doğrulanmadı") & (veri_df["Dogrulama_Notu"] != "")]
    st.dataframe(sup[["Tur_ID", "Tur_Adi", "Bilimsel_Adi", "Dogrulama_Notu"]], use_container_width=True, hide_index=True)

    st.markdown("### 📚 Tür başına kaynakça tabloları")
    st.markdown(
        "**Doğrulama düzeyi:** **A** = kaynak sayfası açılıp künye ve iddia kontrol edildi • **B** = arama sonucunda kaynağın başlığı/adresi "
        "ve iddia özeti görüldü, künyenin tamamı teyit edilmedi • **C** = kaynak adı arama özetinden/bellekten, adres ve künye yeniden "
        "doğrulanmadı • **—** = kaynak bulunamadı. B ve C düzeyindeki kaynakları yarışma raporuna yazmadan önce açıp künyelerini kontrol edin.")
    kaynak_df = pd.DataFrame(KAYNAK, columns=["Tur_ID", "Doğrulanan alan", "Kaynak", "Bağlantı", "Kanıt türü", "Doğrulama düzeyi", "Not"])
    kaynak_df = kaynak_df.merge(veri_df[["Tur_ID", "Tur_Adi", "Bilimsel_Adi", "Tur_Grubu", "Bolge"]], on="Tur_ID")
    kaynak_df = kaynak_df[["Tur_ID", "Tur_Adi", "Bilimsel_Adi", "Tur_Grubu", "Doğrulanan alan", "Kaynak", "Bağlantı", "Kanıt türü", "Doğrulama düzeyi", "Not"]]
    gsec = st.selectbox("Tür grubu:", ["Tümü"] + sorted(kaynak_df["Tur_Grubu"].unique()))
    gosterilen = kaynak_df if gsec == "Tümü" else kaynak_df[kaynak_df["Tur_Grubu"] == gsec]
    st.dataframe(gosterilen, use_container_width=True, hide_index=True)
    st.download_button("Kaynakça tablosu (CSV)", kaynak_df.to_csv(index=False).encode("utf-8-sig"), "kaynakca_tablosu.csv", "text/csv")

    st.markdown("### ⬇️ İndir")
    d1 = indirilebilir(veri_df)
    sutunlar = st.columns(3)
    sutunlar[0].download_button("CSV (UTF-8)", d1.to_csv(index=False).encode("utf-8-sig"), "tehdit_altindaki_55_tur.csv", "text/csv")
    sutunlar[1].download_button("JSON", d1.to_json(orient="records", force_ascii=False).encode("utf-8"), "tehdit_altindaki_55_tur.json", "application/json")
    try:
        tampon = BytesIO()
        with pd.ExcelWriter(tampon, engine="openpyxl") as yazar:
            d1.to_excel(yazar, index=False, sheet_name="Turler")
            duzeltme_df.to_excel(yazar, index=False, sheet_name="Duzeltmeler")
        sutunlar[2].download_button("Excel", tampon.getvalue(), "tehdit_altindaki_55_tur.xlsx",
                                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception:
        sutunlar[2].caption("Excel için openpyxl kurulu değil: pip install openpyxl")

st.markdown("---")
st.caption("📚 TÜBİTAK 2204-A • Veri: kullanıcı tablosu (55 tür) + kaynaklı düzeltmeler • Haritalar il merkezlerine göre yaklaşık konumlandırılmıştır.")
