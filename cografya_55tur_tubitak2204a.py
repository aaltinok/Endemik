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
# Doğrulama düzeyi: A = kaynak sayfası/PDF/özeti bu çalışmada açılıp künye ve ilgili iddia görüldü
#                   B = künye yalnızca başka bir kaynağın atıf listesinde görüldü; kaynağın kendisi açılmadı
#                   C = (kullanılmadı)  — — = kaynak bulunamadı
# Kanıt türü: Birincil (IUCN/BirdLife/hakemli makale/tez/resmî kurum), İkincil (Vikipedi, veri tabanı, derleme), Zayıf (basın)
# (no, doğrulanan alan, kaynak künyesi, bağlantı, kanıt türü, düzey, not)
KAYNAK = [
 (1, "IUCN (VU), türün Türkiye ve Gürcistan'daki yayılışı", 'Kurnaz, M. & Kutrup, B. (2019). New distribution data of the vulnerable Mertensiella caucasica from Gümüşhane, Turkey. Nature Conservation Research 4(1): 109–111. doi:10.24189/ncr.2019.006', 'https://ncr-journal.bear-land.org/article/182', 'Birincil', 'A', "Sayfa açıldı; makale IUCN 2009 (Kaya vd., e.T13198A3418986) VU değerlendirmesine atıf yapar ve türün Gürcistan ile KD Türkiye'ye kısıtlı olduğunu belirtir."),
 (1, "Türkiye'deki iller", 'Amphibian Species of the World (AMNH): Mertensiella djanaschvilii / M. caucasica — Ordu, Giresun, Rize, Trabzon, Artvin, Kars, Bayburt, Gümüşhane', 'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Salamandridae/Salamandrinae/Mertensiella/Mertensiella-djanaschvilii', 'İkincil', 'A', "Sayfa açıldı; Türkiye'deki populasyonların bazı çalışmalarda M. djanaschvilii olarak ayrıldığı belirtilir (taksonomik tartışma)."),
 (2, 'IUCN (LC), yayılış', "Freyhof, J., Yoğurtçuoğlu, B., Jouladeh-Roudbar, A., Kaya, C. (2025). Handbook of Freshwater Fishes of West Asia. De Gruyter, Berlin/Boston: 641–643 (Salmo labrax, 'Black Sea trout')", 'https://tb.plazi.org/GgServer/html/C85F87D2FD24FD7128ABF924FD71FB63', 'Birincil', 'A', 'Plazi işlemi görüldü: Marmara ve Karadeniz havzaları; Conservation status LC.'),
 (2, 'IUCN (LC, 04.11.2022), takson tartışması', 'FishBase: Salmo labrax Pallas, 1814 — IUCN LC (assessed 04 Nov 2022); S. trutta sinonimi önerisi (Kalaycı vd. 2018)', 'https://www.fishbase.org/summary/48205', 'İkincil', 'A', "Sayfa görüldü; 'Black Sea salmon'; Karadeniz'e akan nehirler (Türkiye dışında Makedonya Vardar dahil) → endemik değil. 'Karadeniz Somonu' için birincil kaynak bulunamadı."),
 (3, 'IUCN (NT), endemizm', 'Gül, S. (2020). The most northeastern record of the Turkish endemic viper, Pelias barani (Böhme and Joger, 1984), from northeastern Anatolia: two viper species in a valley. Amphibian & Reptile Conservation 14(3) [General Section]: 218–225 (e269).', 'https://amphibian-reptile-conservation.org/pdfs/Volume/Vol_14_no_3/ARC_14_3_%5BGeneral_Section%5D_218-225_e269.pdf', 'Birincil', 'A', "PDF açıldı: P. barani 'Turkish endemic', IUCN NT; Çağlayan Vadisi (Rize–Artvin) kaydı; tip yeri Adapazarı'nın ~60 km kuzeyi."),
 (3, "Türkiye'deki iller", 'Avcı, A., Bozkurt, E., Akkaya, A., Üzüm, N., Olgun, K. (2021). On additional samples of Vipera berus barani Böhme and Joger, 1983. Iğdır Üniversitesi Fen Bilimleri Enstitüsü Dergisi 11(3): 1725–1733.', 'https://dergipark.org.tr/en/download/article-file/1391752', 'Birincil', 'A', 'Sayfa açıldı: Kestel/Bursa, Ünye/Ordu, Maçka/Trabzon, Ömerler/Bolu kayıtları.'),
 (3, "Türkiye'deki iller", 'Herpetozoa 25(3/4) (2013), Short note: New record of the rare Vipera barani (Zonguldak, Kozlu/Kozluk kaydı). Wien.', 'https://www.zobodat.at/pdf/HER_25_3_4_0183-0188.pdf', 'Birincil', 'A', 'PDF açıldı: Zonguldak kaydı ve Adapazarı tip yeri.'),
 (4, 'Endemizm, Türkçe ad (Sivri sümbül), yayılış (Sivas)', "Tekin, M. & Meriç, Ç. (2013). Morphological and anatomical investigations on endemic Hyacinthella acutiloba in Turkey [Türkçe: Türkiye'ye endemik olan Hyacinthella acutiloba üzerinde morfolojik ve anatomik araştırmalar]. Biological Diversity and Conservation 6(1): 161–168 (Nisan 2013).", 'https://acikerisim.cumhuriyet.edu.tr:443/xmlui/handle/20.500.12418/2868', 'Birincil', 'A', "Kayıt ve özet görüldü: 'Türkiye'ye endemik … Hyacinthella acutiloba K.Press. & Wendelbo (Sivri sümbül)'; örnekler Sivas ilindeki iki doğal alandan; sayfa aralığı Trakya Üniv. yazar sayfasından (161–168). 'Kaçkar' bağlantısı kaynaklarda yok."),
 (4, 'Ulusal kırmızı liste çerçevesi (LR/cd gibi eski kategoriler)', 'Türkiye Bitkileri Kırmızı Kitabı (Ekim, T. vd. 2000) — Bozkır ve Hadim (Konya) endemik bitkileri çalışması bu kaynağa dayanır (DergiPark makalesi)', 'https://dergipark.org.tr/en/download/article-file/214835', 'Birincil', 'B', "Bu çalışmada H. acutiloba'nın kategorisi doğrudan görülmedi; kategori (LR/cd) önceki bir kaynaktan çıkarılmıştı ve teyit edilemedi."),
 (5, 'IUCN (VU), endemizm [E], Türkçe ad (Abant alası), yayılış', 'Çiçek, E., Sungur, S., Fricke, R., Seçer, B. (2023). Freshwater lampreys and fishes of Türkiye; an annotated checklist, 2023. Turkish Journal of Zoology 47(6): 324–468. doi:10.55730/1300-0179.3147', 'https://journals.tubitak.gov.tr/zoology/vol47/iss6/2', 'Birincil', 'A', "Plazi işlemi (S. abanticus, s. 421–422) görüldü: [E] endemik; Türkiye'de ve IUCN (2023): VU; Abant Gölü (Bolu), Sakarya havzası; Karadeniz havzalarına introdüksiyon notu. https://publication.plazi.org/GgServer/html/03F3D57FED22FF9CFD5BF9730255F95D"),
 (5, 'Yayılış, takson', "Freyhof, J., Yoğurtçuoğlu, B., Jouladeh-Roudbar, A., Kaya, C. (2025). Handbook of Freshwater Fishes of West Asia. De Gruyter, Berlin/Boston: 627 (Salmo abanticus, 'Abant trout')", 'https://publication.plazi.org/GgServer/html/C85F87D2FD2AFD6128ABFD54FCDFFC3A', 'Birincil', 'A', 'Plazi işlemi görüldü: Abant Gölü havzası; çeşitli göl ve barajlara introdüksiyon.'),
 (6, 'IUCN (LC)', "BirdLife International (2024/2025). Species factsheet: Krueper's Nuthatch Sitta krueperi. IUCN Red List geçmişi: 2016 ve 2024 Least Concern.", 'https://datazone.birdlife.org/species/factsheet/kruepers-nuthatch-sitta-krueperi/details', 'Birincil', 'A', 'Sayfa içeriği görüldü: kategori geçmişi LC.'),
 (6, "Türkiye'deki yayılış (Antalya, Bolkar)", "Albayrak, T. & Erdoğan, A. (2005/2006). Breeding ecology of Krüper's Nuthatch (Sitta krueperi) near Antalya, Turkey. Israel Journal of Zoology 51(4): 309–314 (BirdLife kaynakçasında); BirdLife IBA: Bolkar Mountains (Türkiye) — Krueper's Nuthatch LC, breeding, abundant", 'https://datazone.birdlife.org/site/factsheet/bolkar-mountains-iba-türkiye/details', 'Birincil', 'A', 'IBA sayfası görüldü; Antalya çalışması BirdLife kaynakça listesinden (makale ayrıca açılmadı).'),
 (7, 'IUCN (tür: LC)', 'Anderwald, P., Ambarlı, H., Avramov, S., Ciach, M., Corlatti, L., Farkas, A., Jovanović, M., Papaioannou, H., Peters, W., Sarasa, M., Šprem, N., Weinberg, P., Willisch, C. (2021). Rupicapra rupicapra (amended version of 2020 assessment). The IUCN Red List of Threatened Species 2021: e.T39255A195863093. doi:10.2305/IUCN.UK.2021-1.RLTS.T39255A195863093.en', 'https://www.wilddocu.de/?p=8835', 'İkincil', 'A', 'Künye wilddocu kaynakça bölümünde ve Vikipedi (LC) kaydında görüldü; IUCN sayfası doğrudan açılmadı.'),
 (7, "Alt tür R. r. asiatica: 'tek tehlikede alt tür', yayılış (KD Türkiye ve Gürcistan)", 'Ambarlı, H. & Ambarlı, D. (2022). Has Endangered Anatolian Chamois a Future at Lesser Caucasus Alpine Grasslands? Asian Grassland Conference, Ankara, 19–21 Nisan 2022, s. 17 (özet bildiri)', 'https://open.metu.edu.tr/handle/11511/106681', 'Birincil', 'A', "Kayıt görüldü: alt tür 'the only endangered chamois subspecies'; Alpin çayırlar, KD Türkiye ve Gürcistan sınırı."),
 (7, 'Türkçe ad, taksonomi, nüfus tahmini (500–750)', "Wilddocu: Anatolian chamois (Rupicapra rupicapra asiatica) — Türkçe adlar: çengel boynuzlu dağ keçisi; H. Ambarlı'ya atfen Türkiye'de 500–750 birey", 'https://www.wilddocu.de/anatolian-chamois-rupicapra-rupicapra-asiatica/', 'İkincil', 'A', 'Blog/derleme niteliğinde; birincil kaynak Ambarlı (2014) olarak anılıyor (künye bu çalışmada görülmedi).'),
 (7, 'Eski IUCN alt tür değerlendirmesi (LC)', "Wilson, D. E. & Mittermeier, R. A. (eds.) (2011). Handbook of the Mammals of the World, Vol. 2 — Rupicapra asiatica (Plazi işlemi): 'Classified as Least Concern on The IUCN Red List (as R. rupicapra asiatica and R. r. caucasica)'", 'https://tb.plazi.org/GgServer/html/03F5071399CBFF70037DF38DF882F95B', 'İkincil', 'A', 'Plazi işlemi görüldü; eski değerlendirme.'),
 (8, 'Endemizm, yayılış (yalnızca Çatalca Yarımadası/İstanbul), tehdit (habitat kaybı)', "Vikipedi: Centaurea hermannii — 'endemic plant of Turkey … found only in Çatalca Peninsula, and threatened by habitat loss' (Öksüz, S., Serin, S., Topçu, G. 1994. Sesquiterpene lactones from Centaurea hermannii atfıyla)", 'https://en.wikipedia.org/wiki/Centaurea_hermannii', 'İkincil', 'A', "Sayfa görüldü. IUCN/ulusal kategori sayfada yok; kategori (PDF: CR) bu çalışmada kaynakla doğrulanamadı. Önceki bir turda gördüğümü sandığım 'EN' ifadesi yeniden bulunamadı ve kullanılmadı."),
 (9, 'IUCN (CR), yayılış', 'Mebert, K., Göçmen, B., Karış, M., İğci, N., Ursenbacher, S. (2016). The Valley of Four Viper Species and a Highland of Dwarfs: Fieldwork on Threatened Vipers in Northeastern Turkey. Reptiles & Amphibians 23(1): 1–9.', 'https://journals.ku.edu/reptilesandamphibians/article/download/14084/12988', 'Birincil', 'A', "PDF açıldı: Montivipera wagneri 'Critically Endangered; a Turkish endemic known from only seven areas'. Not: Vikipedi/Reptile Database tip yerini İran gösterir; kaynaklar çelişkili."),
 (10, 'IUCN (VU, 2023)', 'Karamanlidis, A. A. (2024). Current status, biology, threats and conservation priorities of the Vulnerable Mediterranean monk seal. Endangered Species Research 53: 341–361. doi:10.3354/esr01304', 'https://int-res.com/abstracts/esr/v53/p341-361', 'Birincil', 'A', "Başlık/künye sayfada görüldü ('Vulnerable')."),
 (10, 'IUCN (küresel VU 2023; Doğu Akdeniz EN)', "Marine Mammal Commission: Mediterranean monk seal — IUCN Haziran 2023'te türü Endangered'dan Vulnerable'a aldı", 'https://www.mmc.gov/priority-topics/species-of-concern/mediterranean-monk-seal', 'Birincil', 'A', 'Sayfa içeriği görüldü; Gökova Körfezi (Muğla) görseli.'),
 (10, 'IUCN (VU; Doğu Akdeniz EN), yayılış', 'Akdeniz Koruma Vakfı: Mediterranean monk seal', 'https://akdenizkoruma.org.tr/en/our-work/marine-species/b/mediterranean-monk-seal', 'Birincil', 'A', "Sayfa içeriği görüldü: küresel VU, Doğu Akdeniz'de EN."),
 (10, "Türkiye'deki yayılış (Muğla, Aydın, Antalya, Mersin)", 'Gücü, A. C. & Ok, M. (2009). Occurrence of the critically endangered Mediterranean monk seal at Olympos-Beydağları National Park, Turkey. Zoology in the Middle East 46(1): 3–8; Gücü & Ok, Cilician Basin çalışması (ODTÜ açık erişim)', 'https://open.metu.edu.tr/handle/11511/55655', 'Birincil', 'A', 'ODTÜ kaydı görüldü (Antalya); Cilician Basin kaydı için https://open.metu.edu.tr/handle/11511/31345.'),
 (10, 'IUCN kimliği', 'IUCN Red List: Monachus monachus (e.T13653A238637039; Sea Shepherd haberindeki bağlantı)', 'https://www.iucnredlist.org/species/13653/238637039', 'Birincil', 'B', 'IUCN sayfası bu çalışmada doğrudan açılamadı; bağlantı ikincil kaynaktan alındı.'),
 (11, 'Endemizm, IUCN (EN), yayılış (Kazdağları, Uludağ, Batı Karadeniz)', 'Usta, N. & Tavşanoğlu, Ç. (2023). Anadolu endemiği Kazdağı göknarı (Abies nordmanniana (Stev.) subsp. equi-trojani (Aschers. & Sint. ex Boiss) Coode et Cullen): Bildiklerimiz ve araştırma gereksinimleri. Turkish Journal of Forestry 24(3): 329–345. doi:10.18182/tjf.1293159', 'https://dergipark.org.tr/tr/pub/tjf/article/1293159', 'Birincil', 'A', 'Makale görüldü: endemik, IUCN EN (Knees & Gardner 2011); Biga Yarımadası ile Kızılırmak Deltası arasında; popülasyonlar: Kazdağları, Uludağ, Batı Karadeniz.'),
 (11, 'IUCN künyesi (EN)', 'Knees, S. & Gardner, M. (2011). Abies nordmanniana subsp. equi-trojani. The IUCN Red List of Threatened Species 2011: e.T31325A9626365. doi:10.2305/IUCN.UK.2011-2.RLTS.T31325A9626365.en', 'https://www.wikipedia.org/wiki/Trojan_fir', 'İkincil', 'A', "Künye Vikipedi kaynakçasında görüldü ('Endangered'; Kaz Dağı'nda ~164 km²); IUCN sayfası doğrudan açılmadı. Not: Vikipedi tek lokasyon (Kaz Dağı) der; Usta & Tavşanoğlu daha geniş yayılış verir."),
 (11, 'Yayılış (KB Türkiye), kabul edilen takson', "POWO (Kew): Abies nordmanniana subsp. equi-trojani (Asch. & Sint. ex Boiss.) Coode & Cullen — 'native range NW Türkiye'", 'https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:77084608-1', 'İkincil', 'A', 'Sayfa görüldü.'),
 (12, 'Marmara alt popülasyonu / yönetim birimi', 'Tonay, A. M., Yazıcı, Ö., Dede, A., Bilgin, S., Danyer, E., Aytemiz, I., Maracı, Ö., Öztürk, A. A., Öztürk, B., Bilgin, R. (2016 çevrimiçi; 2017, cilt 28(4)). Is there a distinct harbor porpoise subpopulation in the Marmara Sea? Mitochondrial DNA Part A 28(4): 558–564. doi:10.3109/24701394.2016.1155118', 'https://air.unimi.it/handle/2434/1195941', 'Birincil', 'A', 'Kayıt sayfası ve özet görüldü; makale tam metni kapalı erişim.'),
 (12, 'IUCN (alt tür relicta: EN), endemik alt tür', 'Popov, D. vd. (2023). Assessment of the bycatch level for the Black Sea harbour porpoise in the light of new data on population abundance. Frontiers in Marine Science 10: 1119983. doi:10.3389/fmars.2023.1119983', 'https://frontiersin.org/journals/marine-science/articles/10.3389/fmars.2023.1119983/text', 'Birincil', 'A', "Özet görüldü: P. p. relicta 'endemic subspecies listed as Endangered in the IUCN Red List'."),
 (12, 'IUCN (EN)', 'Birkun, A. Jr. & Frantzis, A. (2008). Phocoena phocoena ssp. relicta. The IUCN Red List of Threatened Species 2008: e.T17030A6737111 (Tonay vd. kaynakçasında ve Heredity 2019 makalesinde atıf).', 'http://dx.doi.org/10.2305/IUCN.UK.2008.RLTS.T17030A6737111.en', 'Birincil', 'B', 'IUCN sayfası doğrudan açılmadı; künye Tonay vd. kaynakçasından görüldü.'),
 (12, 'Yayılış (Marmara, Karadeniz, Kuzey Ege)', "Heredity (2019), s41437-019-0284-1: Black Sea harbour porpoise population genetics ('endangered' by IUCN; Karadeniz, Marmara, Kuzey Ege)", 'https://www.nature.com/articles/s41437-019-0284-1', 'Birincil', 'A', 'Metin parçası görüldü.'),
 (13, 'Alt tür byzantinus: endemik (İstanbul ve çevresi), Türkçe ad', "TÜBİTAK Bilim Teknik (Temmuz 2025). Türkiye'nin endemik bitkileri posteri — 'İstanbul kardeleni – Galanthus plicatus subsp. byzantinus'", 'https://bilimteknik.tubitak.gov.tr/sites/default/files/posterler/bilim_teknik_poster_turkiye_endemik_bitkiler_temmuz_2025.pdf', 'Birincil', 'A', 'Poster metni görüldü.'),
 (13, 'Alt tür byzantinus: yalnızca İstanbul ve çevresine endemik bitkiler listesi', 'Tuncay, H. Ö. & Akalın Urusak, E. (2018). Endemism in Istanbul Plants. European Journal of Biology 77(1): 38–41', 'https://dergipark.org.tr/en/download/article-file/492422', 'Birincil', 'A', "Metin görüldü: Galanthus plicatus subsp. byzantinus İstanbul'a endemik taksonlar arasında; tablo IUCN kategorilerini içerir ama bu alt türün kategorisi görünen parçada yoktu. Yazar adları (Tuncay & Akalın Urusak) sayfa başlığından."),
 (13, "Marmara'daki taksonlar", 'Zubov, D., Konca, M., Davis, A. P. (2019). Galanthus bursanus (Amaryllidaceae), a new snowdrop species endemic to the Marmara Sea region. Kew Bulletin (doi:10.1007/s12225-019-9806-5)', 'https://link.springer.com/article/10.1007/s12225-019-9806-5', 'Birincil', 'A', 'Metin görüldü: Marmara bölgesinde G. plicatus subsp. plicatus ve subsp. byzantinus dahil beş yerli takson.'),
 (14, 'IUCN (NT)', 'UNEP/CMS/RAPTORS/MOS3/Report/Annex VI/Rev.1 — Raptors MOU Action Plan, Category 1: küresel IUCN Kırmızı Liste durumları (2022) — Aegypius monachus NT', 'https://www.cms.int/sites/default/files/document/Raptors_MOS3_report_Annex%206%20Action%20PlanRev1_EN_0.pdf', 'Birincil', 'A', 'PDF içeriği görüldü: Cinereous Vulture NT.'),
 (14, "Bölgesel fark (Akdeniz'de LC) ve dağılım", 'IUCN (2022). Mediterranean raptors red list regional assessment özeti (PDF: raptors-mediterranean-2022)', 'https://www.iucn.org/sites/default/files/2022-11/raptors-mediterranean-2022_compressed.pdf', 'Birincil', 'B', "Belgenin tam başlığı/yazarları görünen parçada yoktu; içerik: Egyptian Vulture Akdeniz'de VU/küresel EN; Cinereous Vulture Akdeniz'de LC/küresel NT; Bearded Vulture Akdeniz'de EN."),
 (15, 'Endemizm, yayılış (Göller Bölgesi: Konya, Isparta, Denizli, Burdur, Afyon), IUCN 2016 (NT)', 'Başkale, E., Sözbilen, D., Polat, F. (2017). Population ecology and distribution of Pelophylax caralitanus (Arikan, 1988), in the Lakes district, southwestern Anatolia, Turkey (Anura: Ranidae). Herpetozoa 29(3/4): 143–153. Wien, 30 Ocak 2017.', 'https://www.zobodat.at/pdf/HER_29_3_4_0143-0153.pdf', 'Birincil', 'A', "PDF açıldı: 'endemic to the Lakes district and its close vicinity'; yerel noktalar Beyşehir (tip yeri), Eğirdir, Eber, Gölcük, Işıklı, Acıgöl, Ağlasun ve Yazıköy (Burdur)."),
 (15, 'IUCN (VU, 2023), İngilizce ad', 'IUCN SSC Amphibian Specialist Group (2023). Pelophylax caralitanus. The IUCN Red List of Threatened Species 2023: e.T135806A176124496. doi:10.2305/IUCN.UK.2023-1.RLTS.T135806A176124496.en (Vikipedi atfı: Vulnerable)', 'https://en.wikipedia.org/wiki/Pelophylax_caralitanus', 'İkincil', 'A', "Sayfa görüldü: 'Anatolian frog or Beyşehir frog'; 2009 değerlendirmesi NT idi (Öz vd. 2009, e.T135806A4203649). IUCN sayfası doğrudan açılmadı."),
 (15, 'Tür statüsü tartışması (P. bedriagae sinonimi)', 'Sinsch, U., Werding, S., Kaya, U. (2023). Diversity of Water Frogs Pelophylax spp. in Turkey: Do Mating Vocalizations Mirror Nominal Taxon Delimitation? Animals 13(11): 1725. doi:10.3390/ani13111725', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10251903', 'Birincil', 'A', "Metin görüldü: P. caralitanus'un P. bedriagae'nin genç sinonimi olduğu sonucuna varılır; Türkiye'deki endemik anuran sayısı bire düşer."),
 (15, 'IUCN (VU), güncel popülasyon (Gölcük)', 'Şirin, A., Kıraç, A., Akyıldız, G. K., Başkale, E. (2024). Assessing population size and survival rate of Pelophylax bedriagae caralitanus, in a well-protected Nature Park in Türkiye. Turkish Journal of Zoology (2024)', 'https://gcris.pau.edu.tr/bitstream/11499/57393/1/Assessing%20population%20size%20and%20survival%20rate%20of%20Pelophylax%20bedriag.pdf', 'Birincil', 'A', "Metin görüldü: 'P. caralitanus has been categorized as Vulnerable (VU)'; yalnızca Göller Bölgesi'nde. Cilt/sayfa bilgisi görünen parçada yoktu."),
 (16, "IUCN alt tür (EN, 2016'dan beri), endemik değil, yayılış ülkeleri", 'Vikipedi: Panthera pardus tulliana — IUCN EN; Türkiye, Kafkasya, Azerbaycan, Gürcistan, Ermenistan, Irak, İran, Türkmenistan, Afganistan', 'https://en.wikipedia.org/wiki/Panthera_pardus_tulliana', 'İkincil', 'A', "Sayfa görüldü; alt tür sınıflandırması: IUCN Cat Specialist Group 2017 tulliana adını Fars parsı için de kullanır. IUCN sayfası doğrudan açılmadı. PDF'teki CR değerlendirmesi için küresel kaynak bulunamadı (eski 1996 IUCN kaydı 'critically endangered' idi)."),
 (16, 'Alt tür durumu (Fars parsı P. p. saxicolor EN), tür VU', 'Jacobson, A. P. vd. (2016). Leopard (Panthera pardus) status, distribution, and the research efforts across its range. PeerJ 4: e1974. doi:10.7717/peerj.1974', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4861552', 'Birincil', 'A', "Metin parçası görüldü: Persian (P. p. saxicolor) Endangered (Khorozyan 2008); tür VU. Yazar listesi parçada görünmedi ('Jacobson vd.' PMC kaydı/başlık eşleşmesiyle)."),
 (16, "Türkiye'de güncel kayıtlar (güney ve batı Türkiye, Akdeniz)", 'Ünal, Y. vd. (2023). New records of the living Anatolian leopard (Panthera pardus tulliana L., 1758) in the Mediterranean region of Turkey. Applied Ecology and Environmental Research 21(2): 1043–1059', 'https://researchgate.net/profile/Mustafa-Ersin/publication/371390661_NEW_RECORDS_OF_THE_LIVING_ANATOLIAN_LEOPARD_PANTHERA_PARDUS_TULLIANA_L_1758_IN_THE_MEDITERRANEAN_REGION_OF_TURKEY/links/64cd606640a524707b97d659/NEW-RECORDS-OF-THE-LIVING-ANATOLIAN-LEOPARD-PANTHERA-PARDUS-TULLIANA-L-1758-IN-THE-MEDITERRANEAN-REGION-OF-TURKEY.pdf', 'Birincil', 'A', "PDF metni görüldü: Anatolian leopard 'distributed in the southern and western regions of Turkey'. Tam yazar listesi parçada yoktu."),
 (16, 'Tarihsel durum (GB Türkiye)', "Borner, M. 'Leopards in Western Turkey'. Oryx (Cambridge Core): P. p. tulliana GB Türkiye'de hayatta; doğu Türkiye'de saxicolor", 'https://cambridge.org/core/services/aop-cambridge-core/content/view/99D7952B135D9E2C66D817F90035BE6F/S0030605300014769a.pdf/leopards-in-western-turkey.pdf', 'Birincil', 'A', 'PDF görüldü; yayın yılı/cilt bilgisi görünen parçada yoktu.'),
 (16, "KD Anadolu'da Anadolu parsı habitat tercihi", 'Sarı, A., Gündoğdu, E., Başkaya, Ş., Arpacık, A. (2020). Habitat preference by the Anatolian leopard (Panthera pardus tulliana Valenciennes, 1856) in Northeastern Anatolia, Türkiye. Belgian Journal of Zoology 150: 153–168. doi:10.26496/bjz.2020.78', 'https://informahealthcare.com/doi/ref/10.1080/24750263.2022.2105963?scroll=top', 'Birincil', 'B', 'Yalnızca künye başka bir makalenin kaynakçasında görüldü; makale açılmadı.'),
 (17, 'Takson adı (Ophrys lycia), yayılış (yalnızca Kaş/Antalya), endemizm', "T.C. Çevre, Şehircilik ve İklim Değişikliği Bakanlığı: Antalya İli, Kaş–Kekova Özel Çevre Koruma Bölgesi tanıtım broşürü (Ophrys lycia — 'Kaş/Likya orkidesi')", 'https://webdosya.csb.gov.tr/db/tabiat/icerikler/kekova-20211124130122.pdf', 'Birincil', 'A', "PDF görüldü: 'dünya üzerinde sadece Antalya'nın Kaş ilçesinde yayılış gösteren ve nesli tehdit altında olan Kaş/Likya orkidesi Ophrys lycia'."),
 (17, 'Endemik (Antalya); Ophrys lycia ve O. climacis', "Deniz, İ. G. Antalya'nın endemik ve tehlike altındaki Ophrys türleri (Acta Horticulturae, ISHS): 'Ophrys lycia and Ophrys climacis are endemic to Antalya … under serious threat'", 'https://ishs.org/ishs-article/1002_3/', 'Birincil', 'A', 'Özet görüldü; cilt/sayfa/yıl bilgisi görünen parçada yoktu (ISHS Acta Horticulturae sayı 1002).'),
 (17, "'Kritik tehlikede (IUCN)' ifadesi, popülasyon ≈200 kök", 'Habertürk (2025/2026 haberi): Nesli tehlike altındaki Likya orkidesi ilk kez tohumdan üretildi — Akdeniz Koruma Derneği & Ege Üniversitesi projesi', 'https://www.haberturk.com/nesli-tehlike-altindaki-likya-orkidesi-ilk-kez-tohumdan-uretildi-3876296', 'Zayıf', 'A', "Haber metni görüldü: Kaş'ta 3 köyde, IUCN 'kritik tehlikede' ifadesi; IUCN kaydı doğrulanamadı. Habere tarih/yayın günü görünen parçada yoktu."),
 (18, 'Endemizm, IUCN (CR, ssp. billae 2017), yayılış (Antalya)', 'Bülbül, U. & Özkan, H. (2021). New locality record of the critically endangered and endemic species, Lyciasalamandra billae (Franzen & Klewen, 1987) (Amphibia: Salamandridae) from Turkey. Turkish Journal of Bioscience and Collections 5(2): 141–145.', 'https://dergipark.org.tr/en/download/article-file/1813538', 'Birincil', 'A', "PDF içeriği görüldü: Türkiye endemiği, yalnızca Antalya'da; IUCN CR (Kaska vd. 2017). Önceki 'Bülbül & Özkan 2022' künyesi YANLIŞTI; doğru yıl 2021."),
 (18, 'IUCN kayıtları', 'IUCN: Lyciasalamandra billae ssp. billae (2017) e.T61915A112693602; tür düzeyi 2023 değerlendirmesi e.T112693185A112694368 (IUCN SSC Amphibian Specialist Group) — Vikipedi atıfları', 'https://en.wikipedia.org/wiki/Lyciasalamandra_billae', 'İkincil', 'B', '2023 tür düzeyi kategorisi bu çalışmada görülemedi; iucnredlist.org/species/112693185/112694368 adresinden teyit edin.'),
 (18, 'Taksonomi, tip yerleri, alt türler', 'Amphibian Species of the World (AMNH): Lyciasalamandra billae', 'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Salamandridae/Salamandrinae/Lyciasalamandra/Lyciasalamandra-billae', 'İkincil', 'A', 'Sayfa içeriği görüldü (Kemer/Konyaaltı, Antalya tip yerleri).'),
 (19, 'Ad (Milas Lalesi), yayılış (Milas/Muğla), endemizm (Batı Anadolu), IUCN (CR, yazarların değerlendirmesi)', 'Eker, İ., Yıldırım, H., Altıoğlu, Y. (2016). Tulipa cinnabarina subsp. toprakii (Liliaceae), a new subspecies from southwestern Anatolia. PhytoKeys 69: 65–70. doi:10.3897/phytokeys.69.9302', 'https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5029141/', 'Birincil', 'A', "Makale metni görüldü: tip yeri Muğla, Milas (Yusufca Köyü); Türkçe adı 'Milas Lâlesi' (Menemen vd. 2013'e göre); batı Anadolu endemiği; IUCN (2012) ölçütlerine göre CR B2ab(i,ii,iii) önerisi (AOO 0,012 km²). NOT: bu CR, makale yazarlarının önerisidir; resmî IUCN Kırmızı Liste girişi olarak doğrulanmadı."),
 (19, 'Takson durumu ve yayılış', "POWO (Kew): Tulipa cinnabarina subsp. toprakii Yıldırım & Eker — kabul edilen alt tür; 'native range SW Türkiye'", 'https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:60472945-2', 'İkincil', 'A', 'Sayfa görüldü.'),
 (19, 'Plazi taksonomik işlem (tip yeri ve tehditler)', 'Plazi: Tulipa cinnabarina K.Perss. subsp. toprakii Yildirim & Eker, 2016 (PhytoKeys 69: 66–70)', 'https://tb.plazi.org/GgServer/html/6DB3033EC32F5E5D938E12F51A183D06', 'Birincil', 'A', 'Sayfa görüldü: Muğla, Milas, Akgedik Barajı yolu; aşırı otlatma ve maden yolu tehditleri.'),
 (20, 'IUCN (EN), yayılış (GB Anadolu + Rodos), endemik değil (tek ülkeye değil)', 'Vikipedi: Liquidambar orientalis — Conservation status: Endangered (IUCN 3.1); Muğla (Köyceğiz–Dalyan) ve Rodos adası', 'https://en.wikipedia.org/wiki/Liquidambar_orientalis', 'İkincil', 'A', 'Sayfa görüldü; IUCN sayfası doğrudan açılmadı.'),
 (20, 'Yayılış: yalnızca GB Türkiye ve Rodos; endemik ve tehlikede', 'Turkish Journal of Botany 47(5), Article 5 (2023): iklim değişikliği ve Liquidambar orientalis dağılımı. doi:10.55730/1300-008X.2774', 'https://journals.tubitak.gov.tr/botany/vol47/iss5/5', 'Birincil', 'A', "Özet görüldü: tersiyer relikt endemik tür; GB Türkiye ve Rodos; 'endemic and endangered'. Yazar listesi parçada yoktu."),
 (20, 'Yayılış (Marmaris, Köyceğiz, Fethiye, Çine, Bucak, Isparta, Antalya)', 'Akbaş, K. (Muğla Sıtkı Koçman Üniversitesi): Liquidambar orientalis Mill. ormanlarının floristik çeşitliliği (DergiPark)', 'https://dergipark.org.tr/en/download/article-file/1182988', 'Birincil', 'B', 'Makale metni görüldü; yayın yılı/dergi adı görünen parçada yoktu.'),
 (21, "Yayılış: doğal aralık yalnızca Düzlerçamı (Antalya); Türkiye'de CR/EN/VU kategorili türler arasında", 'Ünal, Y., Şentürk, Ö., Kavgacı, A., Süel, H., Gülsoy, S., Oğurlu, İ. (2022). Modeling habitat suitability and utilization of the last surviving populations of fallow deer (Dama dama Linnaeus, 1758). Journal of Forestry Research 33(2): 721–730. doi:10.1007/s11676-021-01391-z', 'https://link.springer.com/content/pdf/10.1007/s11676-021-01391-z.pdf', 'Birincil', 'A', "PDF/özet görüldü: 'native to Turkey; range currently confined to Düzlerçamı WRA, Antalya'; makale alageyiği Türkiye'de IUCN CR/EN/VU kategorili hayvanlar arasında sayar (ulusal ölçek)."),
 (21, 'IUCN (2008 değerlendirmesi künyesi)', 'Masseti, M. & Mertzanidou, D. (2008). Dama dama. The IUCN Red List of Threatened Species 2008: e.T42188A10656554. doi:10.2305/IUCN.UK.2008.RLTS.T42188A10656554.en (Ünal vd. 2022 kaynakçasında)', 'https://link.springer.com/article/10.1007/s11676-021-01391-z', 'Birincil', 'B', 'Yalnızca künye görüldü; kategori (küresel LC) IUCN sayfasından bu çalışmada teyit edilmedi.'),
 (21, "Türkiye'deki popülasyon gelişimi", 'Arslangündoğdu, Z., Kasparek, M., Sarıbaşak, H., Kaçar, M. S., Yöntem, O., Şahin, M. T. (2010). Development of the population of the European fallow deer, Dama dama dama (Linnaeus, 1758), in Turkey. Zoology in the Middle East 49(1): 3–12 (Ünal vd. 2022 kaynakçasında)', 'https://link.springer.com/article/10.1007/s11676-021-01391-z', 'Birincil', 'B', 'Yalnızca künye görüldü; makale açılmadı.'),
 (22, 'IUCN (NT, 1998), endemik değil, yayılış (Datça; Girit ana popülasyon)', 'Médail, F. vd. (2019). What is a tree in the Mediterranean Basin hotspot? A critical analysis. Forest Ecosystems 6: 19, Tablo 3. doi:10.1186/s40663-019-0170-6', 'https://forestecosyst.springeropen.com/articles/10.1186/s40663-019-0170-6/tables/3', 'Birincil', 'A', "Tablo görüldü: Phoenix theophrasti NT (IUCN v2.3, 1998), 'Cyprus, Greece (Turkey)'; ana popülasyonlar Girit'te, Datça Yarımadası'nda küçük stantlar. Yazar listesi parçada görünmedi (makale künyesi sayfa başlığından)."),
 (22, 'Yayılış (Datça, Kumluca–Karaöz, Bodrum–Gölköy)', 'WWF Terrestrial Ecoregions: Southeastern Europe — Aegean and Western Turkey sclerophyllous and mixed forests (PA1201) açıklaması', 'https://ecoregions.worldwildlife.org/ecoregions/pa1201', 'İkincil', 'A', "Sayfa görüldü: Datça ve Kumluca–Karaöz derin kıyı vadileri, Bodrum–Gölköy ve Girit; 'bilinen tek populasyonlar'."),
 (23, 'Yayılış (Ağrı/Iğdır — Ararat bölgesi)', 'Mulder, J. (2019). Annotated checklist of the herpetofauna (Amphibia, Reptilia) of Mount Ararat and surroundings. Amphibian & Reptile Conservation 13(1) [General Section]: 162–172 (e175).', 'https://archive.org/download/biostor-286407/biostor-286407.pdf', 'Birincil', 'A', 'PDF içeriği görüldü: Z. hohenackeri kayıtları (Iğdır, Ağrı, Ararat). Plazi işlemi: https://publication.plazi.org/GgServer/html/6F5A87BDFFE2FFC8FF356DF107D978D7'),
 (23, 'IUCN (dünya: LC)', 'EUNIS (EEA): Zamenis hohenackeri — IUCN Red List World: Least Concern', 'https://eunis.eea.europa.eu/species/316302', 'İkincil', 'A', 'Sayfa görüldü. IUCN kaynağı: Hraoui-Bloquet vd. (2009), e.T157251A5060528 (Vikipedi atfı).'),
 (23, 'Endemik değil, yayılış ülkeleri, alt türler', 'Vikipedi: Transcaucasian ratsnake (Z. hohenackeri) — Ermenistan, Azerbaycan, Gürcistan, İran, Irak, İsrail, Lübnan, Rusya, Suriye, Türkiye; alt tür Z. h. lyciensis Hofmann vd. 2018 (GB Türkiye)', 'https://en.wikipedia.org/wiki/Transcaucasian_ratsnake', 'İkincil', 'A', 'Sayfa görüldü. Alt tür açıklaması: Zoologisches Forschungsmuseum Koenig kaydı https://bonn.leibniz-lib.de/de/node/12395 (dergi adı bu çalışmada teyit edilmedi).'),
 (24, 'IUCN (CR), yayılış (Antalya, Kohu Dağı)', 'Zinenko, O., Avcı, A., Spitzenberger, F., Tupikov, A., Shiryaev, K., Bozkurt, E., Ilgaz, Ç., Stümpel, N. (2016). Rediscovered and critically endangered: Vipera anatolica Eiselt & Baran, 1970, of the western Taurus Mountains (Turkey), with remarks on its ecology. Herpetozoa 28(3/4): 141–148.', 'https://www.zobodat.at/pdf/HER_28_3_4_0141-0148.pdf', 'Birincil', 'A', 'PDF açıldı: IUCN CR (Tok vd. 2009), Kohu Dağı/Elmalı/Antalya, Batı Toroslar.'),
 (24, 'Yayılış: Doğu Antalya alt türü (senliki)', 'Göçmen, B., Mebert, K., Karış, M., Oğuz, M. A., Ursenbacher, S. (2017). A new population and subspecies of the critically endangered Anatolian meadow viper Vipera anatolica in eastern Antalya province. Amphibia-Reptilia 38(3): 289–305.', 'https://edoc.unibas.ch/60825', 'Birincil', 'A', 'Kayıt sayfası görüldü (tam metin yok).'),
 (24, 'IUCN (CR), alt türler, ad', 'Reptile Database: Vipera anatolica Eiselt & Baran, 1970 — IUCN Red List: Critically Endangered (CR); alt türler V. a. anatolica ve V. a. senliki', 'https://reptile-database.reptarium.cz/Vipera/anatolica', 'İkincil', 'A', 'Sayfa görüldü.'),
 (25, 'Endemizm (Bolkar Dağları), IUCN (EN 1996; CR 2008), yayılış (Niğde, Mersin)', 'Başkale, E., Çevik, İ. E., Kaya, U., Kumlutaş, Y., Olgun, K. New data on the distribution of the Taurus Frog Rana holtzi Werner, 1898, in the Bolkar Mountains of Turkey (Anura: Ranidae). Herpetozoa 24(3/4): 113–120 (Wien; yıl bilgisi dosyada görülmedi).', 'https://www.zobodat.at/pdf/HER_24_3_4_0113-0120.pdf', 'Birincil', 'A', "PDF açıldı: 'rare local endemic of the Bolkar Mountains … provinces of Niğde and Mersin'; IUCN'de 1996'dan beri EN, 2008'de CR (Olgun vd. 2008); Bern Sözleşmesi Ek II."),
 (25, 'Yayılış (Karagöl, Çiniligöl, Eğrigöl), tür statüsü', 'Baran, İ., Ilgaz, Ç., Kumlutaş, Y., Olgun, K., Avcı, A., İret, F. (2007). On New Populations of Rana holtzi and Rana macrocnemis (Ranidae: Anura). Turkish Journal of Zoology 31(3): 241–247.', 'https://journals.tubitak.gov.tr/zoology/vol31/iss3/7', 'Birincil', 'A', "Kayıt/özet görüldü: R. holtzi Karagöl, Çinigöl ve Eğrigöl'den (Bolkar Dağları)."),
 (25, 'IUCN (CR), güncel durum', "Anadolu Ajansı / Daily Sabah: Global warming threatens Türkiye's critically endangered Taurus frog (uzman: M. Karış, Nevşehir Hacı Bektaş Veli Üniversitesi) — IUCN Kırmızı Liste: CR", 'https://aa.com.tr/en/environment/global-warming-threatens-turkiyes-critically-endangered-taurus-frog-expert/2733828', 'İkincil', 'A', "Haber metni görüldü: CR; Bolkar'da 5–6 popülasyon (~50.000 birey iddiası)."),
 (25, 'Takson geçerliliği tartışması', "Vikipedi: Rana holtzi — 'endemic to Turkey'; tür R. macrocnemis'in alt türü/ sinonimi olabilir (IUCN 3.1: CR)", 'https://en.wikipedia.org/wiki/Rana_holtzi', 'İkincil', 'A', 'Sayfa görüldü.'),
 (26, 'Endemizm, IUCN (DD), yayılış (Silifke–Erdemli)', 'Çetintaş, O., Matur, F., Sözen, M. (2017). Distribution and conservation of Acomys cilicicus (Mammalia: Rodentia) in Turkey. Turkish Journal of Zoology 41(6): 1059–1068. doi:10.3906/zoo-1606-57', 'https://journals.tubitak.gov.tr/zoology/vol41/iss6/11', 'Birincil', 'A', "Sayfa/özet görüldü: Türkiye'ye endemik; IUCN DD; Silifke ile Erdemli arasında iki izole populasyon (~104,5 km²)."),
 (26, 'IUCN (DD, 2019; eskiden CR)', 'Gerrie, R. & Kennerley, R. (2019). Acomys cilicicus. IUCN Red List 2019: e.T264A22453458 (Vikipedi atfı); Vikipedi: Asia Minor spiny mouse', 'https://en.wikipedia.com/wiki/Acomys_cilicicus', 'İkincil', 'A', "Sayfa görüldü; 'previously Critically Endangered, now Data Deficient'. IUCN sayfası doğrudan açılmadı."),
 (26, 'Taksonomik belirsizlik (insan aracılı introdüksiyon hipotezi)', 'Matur, F., Çetintaş, O., Irmak, S., Çolak, F., Ekmen, H., Mustafaoğlu, G., Sözen, M. Assessing the Taxonomic Status and Evolutionary History of Acomys cilicicus: Insights from mtDNA Analysis (Balıkesir Üniv. açık erişim)', 'https://acikerisim.balikesir.edu.tr/bitstreams/7904580d-5680-4459-ac6b-b396b3190f9f/download', 'Birincil', 'A', "Metin görüldü: ~120 km² kıyı şeridi; olası insan aracılı introdüksiyon — 'endemik' ifadesi tartışmalı. Dergi/yıl bilgisi dosyada görülmedi."),
 (26, 'Türkçe ad, yayılış (Silifke–Kumkuyu)', "'Türkiye dikenli faresi Acomys cilicicus'un yayılış alanının belirlenmesi' (YÖK Açık Bilim kaydı)", 'https://acikbilim.yok.gov.tr/handle/20.500.12812/596994', 'Birincil', 'A', 'Kayıt görüldü: Silifke–Kumkuyu, ~80–90 km².'),
 (27, 'IUCN (CR), endemizm, yayılış (Kızılırmak havzası, Sultan Sazlığı)', 'Vikipedi: Anatolichthys (Aphanius) danfordii — IUCN CR (Freyhof 2014, IUCN Red List 2014: e.T19483002A19848296); Kızılırmak ve yukarı Seyhan havzalarına endemik; Sultan Sazlığı', 'https://en.wikipedia.org/wiki/Anatolichthys_danfordii', 'İkincil', 'A', "Sayfa görüldü. IUCN sayfası (iucnredlist.org/species/19483002/19848296) doğrudan açılmadı. Türkçe ad için kaynak bulunamadı; 'Sultan Sazlığı Dişli Sazancığı' adı tarafımızca önerilen çevirmedir."),
 (27, 'Sultan Sazlığı balık faunası, endemizm', 'DergiPark makalesi: Sultan Sazlığı Balık Faunası ve Seyhan Havzasından Giriş Yapan Balık Türlerinin Çeşitlilik ve Korunma Üzerine Olası Etkileri (A. danfordii endemik türler arasında)', 'https://dergipark.org.tr/en/download/article-file/1367089', 'Birincil', 'A', 'Metin görüldü; yazar ve dergi bilgisi görünen parçada yoktu.'),
 (27, 'Yaşam döngüsü, endemizm', 'Life-history traits of Aphanius danfordii (Boulenger, 1890), endemic to Kızılırmak Basin (Turkey). Journal of Applied Ichthyology (2012), doi:10.1111/jai.12036 (Vikipedi kaynakçasında)', 'http://onlinelibrary.wiley.com/doi/10.1111/jai.12036/abstract', 'Birincil', 'B', 'Yalnızca künye Vikipedi kaynakçasından görüldü.'),
 (28, 'IUCN: küresel VU; Akdeniz alt popülasyonu LC', 'Aidek, A. E., Saad, A., Jablonski, D., Esterbauer, H., Fritz, U. (2024). Turtles and tortoises of Syria: Diversity, distribution, and conservation. Zootaxa 5506(2): 151–193 (Caretta caretta, s. 158)', 'https://tb.plazi.org/GgServer/html/03B9F52AC722FF8304B62DBDF108F875', 'Birincil', 'A', "Plazi işlemi görüldü: 'IUCN Red List Category: Vulnerable (VU A2b); Mediterranean subpopulation: Least Concern (LC)'."),
 (28, 'Akdeniz alt popülasyonu LC (2015), korumaya bağımlı; yuvalama alanları', 'Casale, P. & Tucker, A. D. (2017). Caretta caretta (amended version of 2015 assessment). IUCN Red List of Threatened Species; Casale, P. vd. (2018). Mediterranean sea turtles: current knowledge and priorities for conservation and research. Endangered Species Research 36: 229–267. doi:10.3354/esr00901', 'https://arpi.unipi.it/retrieve/e0d6c92e-82d8-fcf8-e053-d805fe0aa794/Casale%20et%20al%202018_MedRev%2bSuppl.pdf', 'Birincil', 'A', "Casale vd. 2018 PDF'i görüldü (Akdeniz'de yuvalama: Yunanistan, Türkiye, Kıbrıs, Libya). Alt popülasyon LC bilgisi Exeter/ Saad vd. metinlerinde Casale & Tucker 2017'ye atıfla görüldü; IUCN sayfası doğrudan açılmadı."),
 (28, 'Akdeniz alt popülasyonu Kırmızı Liste değerlendirmesi', 'IUCN Marine Turtle Specialist Group açıklaması (aktaran Archelon, 11.01.2016): New IUCN Red List Assessment of the Loggerhead Sea Turtle in the Mediterranean', 'https://archelon.gr/en/news/new-iucn-red-list-assessment-of-the-loggerhead-sea-turtle-caretta-caretta-in-the-mediterranean-long-term-protection-pays-off', 'İkincil', 'A', "Sayfa görüldü: 10 alt popülasyon CR–LC arasında; 'korumanın uzun vadeli faydası'. Alt popülasyonun LC olması ulusal/yerel risk olmadığı anlamına gelmez."),
 (29, 'Endemizm, yayılış (Sütçüler/Isparta; Göller Bölgesi)', 'Yıldız, G., Temel, H. E., Kırımer, N. — 5-Lipoxygenase enzyme inhibitory activity of Origanum minutiflorum O. Schwarz et P.H. Davis various extracts (Van YYÜ AVESİS bildiri özeti)', 'https://avesis.yyu.edu.tr/publication/details/ec058115-3271-44a1-93b4-0963ce25015c/oai', 'Birincil', 'A', "Özet görüldü: 'endemic species … collected from Sütçüler, Isparta'. Bildiri/dergi adı görünen parçada yoktu."),
 (29, 'Göller Bölgesi yerel endemiği (Isparta, Antalya vb.), tehdit kategorileri dağılımı', "Süleyman Demirel Üniversitesi Fen Bilimleri Enstitüsü Dergisi — Göller Yöresi endemik bitkileri (doi:10.19113/sdufenbed.435174): 'Local endemics that have economic importance in the region are Origanum minutiflorum…'", 'https://dx.doi.org/10.19113/sdufenbed.435174', 'Birincil', 'A', 'Özet görüldü; yazar listesi görünmedi. Bu kaynak türün tek tek IUCN kategorisini vermez.'),
 (29, 'Dağ yamaçları (Dedegül), Isparta', 'Özçelik, H. Flora of Dedegül Mountain and Its Effects to Agricultural Production of Lakes Region (S. Demirel Üniv. Fen-Edebiyat Fak., Isparta; DergiPark) — Origanum minutiflorum ticari kekik olarak anılır', 'https://dergipark.org.tr/en/download/article-file/608991', 'Birincil', 'A', 'Metin görüldü; dergi adı/cilt bilgisi görünen parçada yoktu (başvuru tarihi: 11 Haziran 2018).'),
 (30, 'IUCN (EN)', 'UNEP/CMS/RAPTORS/MOS3/Report/Annex VI/Rev.1 — Raptors MOU Action Plan, Category 1: küresel IUCN Kırmızı Liste durumları (2022) — Neophron percnopterus EN (2015 yürürlük tarihli Annex 3 listesinde de EN)', 'https://www.cms.int/sites/default/files/document/Raptors_MOS3_report_Annex%206%20Action%20PlanRev1_EN_0.pdf', 'Birincil', 'A', 'PDF içeriği görüldü: Egyptian Vulture EN (Akdeniz bölgesinde VU).'),
 (31, 'IUCN (EN)', 'UNEP/CMS/RAPTORS/MOS3/Report/Annex VI/Rev.1 — Raptors MOU Action Plan, Category 1: küresel IUCN Kırmızı Liste durumları (2022) — Aquila nipalensis EN', 'https://www.cms.int/sites/default/files/document/Raptors_MOS3_report_Annex%206%20Action%20PlanRev1_EN_0.pdf', 'Birincil', 'A', 'PDF içeriği görüldü: Steppe Eagle EN.'),
 (32, 'IUCN (NT), Türkiye illeri ve alt türleri', 'Candan, K. (2022). Distribution range expansion of Salamandra infraimmaculata Martens, 1885 (Caudata: Salamandridae) in Anatolia, Turkey, with a new locality record. Amphibian & Reptile Conservation 16(1) [General Section]: 136–147 (e307). Yayın: 15 Mart 2022.', 'https://amphibian-reptile-conservation.org/pdfs/Volume/Vol_16_no_1/ARC_16_1_%5BGeneral_Section%5D_136-147_e307.pdf', 'Birincil', 'A', "PDF açıldı: 'currently classified as Near Threatened by the IUCN'; Hatay (S. i. infraimmaculata); Adana, Mersin, Malatya (S. i. orientalis); Bitlis, Erzincan (S. i. semenovi); yeni kayıt: Konya (Ivriz/Halkapınar)."),
 (32, 'IUCN (NT), tahmini dağılım', 'Kurnaz, M. (2022). Predicted current and future distribution of the fire salamander, Salamandra infraimmaculata in Turkey. Journal of Wildlife and Biodiversity 6(4): 82–96. doi:10.5281/zenodo.7067459', 'https://zenodo.org/records/7067459/files/82-96%20Muamer%20research%20articlde.pdf', 'Birincil', 'A', "PDF açıldı: 'According to IUCN, S. infraimmaculata has been classified as NT'; Türkiye'de güneydoğu ve güney Anadolu'da dar bir alanda yaşar."),
 (32, 'IUCN 2023 değerlendirmesi künyesi; Türkçe/İngilizce adlar', 'Özkan, H. & Bülbül, U. (2024). Northernmost Locality Record of the Near Eastern Fire Salamander, Salamandra infraimmaculata (Martens, 1885) in Türkiye. Cumhuriyet Science Journal 45(2): 210–215. doi:10.17776/csj.1348667 (kaynakçada IUCN SSC ASG 2023, e.T59466A175607822)', 'https://dergipark.org.tr/en/pub/csj/article/1348667', 'Birincil', 'A', 'Künye görüldü; IUCN 2023 sayfası doğrudan açılmadı.'),
 (32, "Alt tür adları ('Turkish Fire Salamander' = orientalis)", 'Amphibian Species of the World (AMNH): Salamandra infraimmaculata Martens, 1885', 'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Salamandridae/Salamandrinae/Salamandra/Salamandra-infraimmaculata', 'İkincil', 'A', "Sayfa görüldü: 'Hatay Semenderi' adı yalnızca nominat alt tür için geçerli olabilir; kaynaklarda bu ad bulunmadı."),
 (33, 'Endemizm (yalnızca Gölbaşı/Ankara), IUCN (CR)', 'Çakaroğulları, D. (2005). The population biology of a narrow endemic, Centaurea tchihatcheffii Fisch. & Mey. (Compositae), in Ankara, Turkey. ODTÜ Fen Bilimleri Enstitüsü yüksek lisans tezi, Eylül 2005, 89 s. (danışman: C. C. Bilgin)', 'https://open.metu.edu.tr/bitstream/handle/11511/15542/index.pdf', 'Birincil', 'A', "Tez içeriği görüldü: 'critically endangered annual plant … only in Gölbaşı, Ankara'."),
 (33, 'Endemizm, yayılış, tehditler, CR', 'Ergüner Baytok, Y. (2008). Population status, threats and conservation approaches for a highly threatened endemic plant, Centaurea tchihatcheffii Fisch. & Mey. ODTÜ doktora tezi (danışman: C. C. Bilgin)', 'https://open.metu.edu.tr/handle/11511/20202', 'Birincil', 'A', "Kayıt görüldü: 'critically endangered annual endemic plant found only in Ankara'."),
 (33, 'IUCN (CR), Bern Sözleşmesi, yerel adlar (yanardöner, sevgi çiçeği)', 'Türk Farmasötik Bilimler Dergisi (Turkish Journal of Pharmaceutical Sciences) 10(2): 313–318 (2013) — Farklı renkteki Centaurea tchihatcheffii çiçek uçucu yağları', 'https://turkjps.org/pdf/68f48462-babf-415b-b878-1e392d1c83af/articles/12398/313-318.pdf', 'Birincil', 'A', "PDF görüldü: 'local endemic … CR'; Gölbaşı, Hacılar köyü. Yazar listesi parçada yoktu."),
 (33, 'Bern Sözleşmesi, yerel koruma', 'Vikipedi: Centaurea tchihatcheffii (Tan & Vural 2007, Plant Systematics and Evolution 263: 203–207 atfı)', 'https://Www.wikipedia.org/wiki/Centaurea_tchihatcheffii', 'İkincil', 'A', 'Sayfa görüldü.'),
 (34, 'Endemizm, yayılış (Eber–Akşehir, Afyonkarahisar), takson adı', 'Yıldız, M., Pehlivan, E., Terzi, H. (2017). Proteomic analysis of flowers at two developmental stages in Thermopsis turcica (Fabaceae). Turkish Journal of Botany 41: 234–243. doi:10.3906/bot-1608-10', 'https://aj.tubitak.gov.tr/botany/issues/bot-17-41-3/bot-41-3-2-1608-10.pdf', 'Birincil', 'A', 'PDF içeriği görüldü: Türkiye endemiği; Eber Gölü güneyi ve Akşehir Gölü güneybatısı; Vuralia turcica adı (Uysal vd. 2014).'),
 (34, 'IUCN kategorisi (CR), Afyonkarahisar endemiği', "Cenkci ve ark. (2012). Afyonkarahisar Endemiği Bir Bitki Türü: Thermopsis turcica'nın Dünü, Bugünü ve Ekonomiye Kazandırılması. AKÜ Fen Bilimleri Dergisi (AKÜ FEBİD) 12: 021002", 'https://dergipark.org.tr/download/article-file/18408', 'Birincil', 'A', 'Metin görüldü: IUCN kriterlerine göre CR; dağılım Afyonkarahisar sınırları içinde. Tam yazar listesi görünen parçada yoktu.'),
 (34, 'CR, Eber ve Akşehir çevresi', "Afyon Kocatepe Üniversitesi, Fen ve Mühendislik Bilimleri Dergisi 15: Endemik Thermopsis turcica'nın Morfolojik, Anatomik ve Karyolojik Özellikleri (Temel ve ark.; kurum deposu kaydı)", 'http://hdl.handle.net/11630/4118', 'Birincil', 'A', "Kayıt görüldü: 'çok tehlikede (CR)'. Yayın yılı ve sayfa bilgisi bu çalışmada teyit edilmedi."),
 (34, 'Cins adı değişikliği', 'Uysal, T., Ertuğrul, K., Bozkurt, M. (2014). A new genus segregated from Thermopsis (Fabaceae: Papilionoideae): Vuralia. Plant Systematics and Evolution 300(7): 1627–1637. doi:10.1007/s00606-014-0988-x', 'https://en.wikipedia.org/wiki/Vuralia', 'İkincil', 'B', 'Künye Vikipedi atfından görüldü; makale açılmadı.'),
 (35, '—', 'Kaynak bulunamadı', '', '—', '—', 'Bu çalışmada iki ayrı arama turunda kaynak bulunamadı; PDF değeri korundu.'),
 (36, '—', 'Kaynak bulunamadı', '', '—', '—', 'Bu çalışmada iki ayrı arama turunda kaynak bulunamadı; PDF değeri korundu.'),
 (37, 'Yayılış, endemizm (Eğirdir/Kovada; Eflatun Pınarı)', 'Freyhof, J., Özuluğ, M., Saç, G. (2017). Neotype designation of Aphanius iconii, first reviser action to stabilise the usage of A. fontinalis and A. meridionalis and comments on the family group names of fishes placed in Cyprinodontidae (Teleostei: Cyprinodontiformes). Zootaxa 4294(5): 573–585. doi:10.11646/zootaxa.4294.5.6', 'https://www.mapress.com/zt/article/view/zootaxa.4294.5.6', 'Birincil', 'A', 'Künye sayfada görüldü; Plazi işlemi (zenodo.org/records/6010906): neotip Eğirdir (Isparta), Eflatun Pınarı (Konya) populasyonu A. iconii olarak tanımlandı.'),
 (37, 'IUCN (NE)', 'FishBase: Anatolichthys (Aphanius) iconii — IUCN Red List Status: Not Evaluated', 'https://fishbase.mnhn.fr/summary/Aphanius-iconii.html', 'İkincil', 'A', 'Sayfa görüldü.'),
 (37, 'Yayılış, önerilen kategori (VU), İngilizce ad', "Freyhof, J., Yoğurtçuoğlu, B., Jouladeh-Roudbar, A., Kaya, C. (2025). Handbook of Freshwater Fishes of West Asia. De Gruyter, Berlin/Boston: 705–706 (Anatolichthys iconii; 'Eğirdir killifish'). doi:10.1515/9783111677811", 'https://tb.plazi.org/GgServer/html/C85F87D2FD64FD2E2B39FF5EFEC1FD3E', 'Birincil', 'A', 'Plazi işlemi görüldü: Eğirdir ve Kovada havzaları, Köprüçay ve Aksu üst kolundaki iki kaynak; koruma durumu kitapta VU olarak verilmiş (resmî IUCN değerlendirmesi değil).'),
 (37, 'Geçerli takson adı', "Eschmeyer's Catalog of Fishes: Aphanius iconii Akşiray 1948 = geçerli Anatolichthys iconii; dağılım: Eğirdir ve Kovada gölleri, Isparta", 'https://researcharchive.calacademy.org/research/ichthyology/catalog/fishcatget.asp?spid=39032', 'Birincil', 'A', 'Sayfa görüldü.'),
 (38, 'Endemik alt tür; alt tür IUCN EN; tür NT', 'Atağ, G., Kaptan, D., Yüncü, E., Vural, K. B., Mereu, P., Pirastru, M. vd., Somel, M. (2024). Population genomic history of the endangered Anatolian and Cyprian mouflons in relation to worldwide wild, feral, and domestic sheep lineages. Genome Biology and Evolution 16(5): evae090 (PMC11109821)', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC11109821/', 'Birincil', 'A', "Metin görüldü: Anatolian ve Cyprian mouflon 'two endemic subspecies'; her ikisi IUCN'de Endangered (Michel & Ghoddousi 2020); tür (O. gmelini) 2024 itibarıyla NT; Anatolian mouflon ~1.200 birey. Yazar listesi parçada kısmen görüldü."),
 (38, 'IUCN: tür NT, alt tür anatolica EN', "Michel, S. & Ghoddousi, A. (2020). Ovis gmelini (Mouflon). The IUCN Red List of Threatened Species (Galemys 38 (2026), Michel makalesinde atıf: 'Anatolian mouflon … Endangered (Michel & Ghoddousi 2020a)')", 'https://secem.es/sites/default/files/galemys/articles/Galemys-38-2026-F1-%20Michel.pdf', 'Birincil', 'A', 'PDF metni görüldü; IUCN sayfası doğrudan açılmadı.'),
 (38, 'Yayılış (Konya Bozdağ), eski VU kategorisi', 'Özdirek, L. (2009). Estimation of demography and seasonal habitat use patterns of Anatolian mouflon (Ovis gmelinii anatolica) population in Konya Bozdağ Protection Area using distance sampling. ODTÜ yüksek lisans tezi (danışman: A. Kence)', 'https://open.metu.edu.tr/bitstream/handle/11511/18923/index.pdf', 'Birincil', 'A', "Tez içeriği görüldü: 'endemic ungulate subspecies … IUCN Vulnerable'; Konya–Bozdağ'daki tek doğal populasyon. Not: tezdeki yazım 'gmelinii'; güncel çalışmalarda 'gmelini'."),
 (38, 'Yeniden salım alanları (doğal populasyon yalnızca Konya)', "Vikipedi: Mouflon (O. g. anatolica: çekirdek populasyon Konya; Ankara, Eskişehir vb.'ne yeniden salındı)", 'https://en.wikipedia.org/wiki/Mouflon', 'İkincil', 'A', 'Sayfa görüldü.'),
 (39, 'Endemizm (Orta/Kuzey Anadolu), Türkçe ad', "IUCN SSC Turkey Plant Red List Authority (2020). 2020 Report (H. Duman, Ö. Balkız, A. E. Yaprak, koordinatörler): fotoğraf başlığı 'Crocus ancyrensis, endemic to Central Anatolia'", 'https://www.iucn.org/sites/default/files/2023-12/2020-turkey-plant-rla-report_publication.pdf', 'Birincil', 'A', 'PDF görüldü. Raporlar Türkiye endemik bitkilerinin IUCN değerlendirmelerinin sürdüğünü (2023 raporunda yayımlanan yeni ulusal değerlendirme sayısı: 0) belirtir; bu nedenle tür için resmî kategori doğrulanamadı.'),
 (39, 'Endemizm', "TÜBİTAK Bilim Teknik (Temmuz 2025). Türkiye'nin endemik bitkileri posteri — 'Ankara çiğdemi – Crocus ancyrensis'", 'https://bilimteknik.tubitak.gov.tr/sites/default/files/posterler/bilim_teknik_poster_turkiye_endemik_bitkiler_temmuz_2025.pdf', 'Birincil', 'A', 'Poster metni görüldü.'),
 (39, 'Yayılış (Kuzey ve Orta Türkiye), tip yeri Ankara', "Vikipedi: Crocus ancyrensis; POWO/Species Wikimedia (tip yeri 'wild near Angora')", 'https://en.wikipedia.org/wiki/Crocus_ancyrensis', 'İkincil', 'A', "Sayfa görüldü: 'endemic to North and Central Turkey'. IUCN kategorisi sayfada yoktur."),
 (40, 'Endemizm, Türkçe ad (Anadolu Benekli Semenderi), yayılış (Doğu/Güneydoğu Anadolu)', "Yıldız, M. Z., Bozkurt, M. A., Akman, B., Özcan, A. F., Çiçek, K., Sami, E. vd. (2018). Some new records of Anatolia Newt, Neurergus strauchii (Steindachner 1887) from Eastern Anatolia, Turkey [Türkçe başlık: Türkiye'deki Anadolu Benekli Semenderi, Neurergus strauchii, için Güneydoğu Anadolu'dan yeni kayıtlar]. Biological Diversity and Conservation 11(1): 120–124.", 'https://dergipark.org.tr/en/pub/biodicon/article/761846', 'Birincil', 'A', "Makale sayfası/PDF görüldü: 'endemic species'; Doğu ve Güneydoğu Anadolu'dan 32 yeni lokalite (2005–2017). Girişte yayılış 'orta Anadolu'dan' başlayarak tarif edilir (cümle parçada kesik)."),
 (40, 'IUCN (VU, 2009)', 'Papenfuss, T., Sparreboom, M., Tok, V. vd. (2009). Neurergus strauchii. The IUCN Red List of Threatened Species 2009: e.T14735A4458797. doi:10.2305/IUCN.UK.2009.RLTS.T14735A4458797.en (Vikipedi atfı)', 'https://en.wikipedia.org/wiki/Neurergus_strauchii', 'İkincil', 'A', "Sayfa görüldü: Vulnerable (IUCN 3.1); 'found only in Turkey'. IUCN sayfası doğrudan açılmadı."),
 (40, 'Alt türler ve Tunceli (Doğu Anadolu) kayıtları', 'Olgun, K., Avcı, A., Bozkurt, E., Üzüm, N., Olgun, H., Ilgaz, Ç. (2016). A new subspecies of Anatolia newt, Neurergus strauchii (Steindachner, 1887) (Urodela: Salamandridae), from Tunceli, Eastern Turkey (Yıldız vd. 2018 kaynakçasında); Herpetologica 65(3) (2009) — N. s. strauchii ve N. s. barani genetik karşılaştırması', 'https://bioone.org/journals/herpetologica/volume-65/issue-3', 'Birincil', 'B', 'Künyeler başka bir makalenin kaynakçasında/özetinde görüldü; makaleler açılmadı.'),
 (41, 'IUCN (EN, 2023)', 'BirdLife International (2024). Species factsheet: Great Bustard Otis tarda. IUCN Red List geçmişi: 2023 Endangered, A3cd+4cd.', 'https://datazone.birdlife.org/species/factsheet/great-bustard-otis-tarda/details', 'Birincil', 'A', 'Sayfa içeriği görüldü.'),
 (41, 'IUCN künyesi (EN, 2023)', 'BirdLife International (2023). Otis tarda Linnaeus, 1758. The IUCN Red List of Threatened Species 2023: doi:10.2305/IUCN.UK.2023-1.RLTS.T22691900A226280431.en (GBIF threatStatus kaydı: ENDANGERED)', 'https://api.gbif.org/v1/species/176610773/distributions', 'İkincil', 'A', 'GBIF kaydı görüldü; IUCN sayfası doğrudan açılmadı.'),
 (41, "Türkiye'deki durum", 'Karakaş, R. & Akarsu, F. (2009). Recent status and distribution of the Great Bustard, Otis tarda, in Turkey. Zoology in the Middle East 48: 25–34 (BirdLife kaynakçasında)', 'https://datazone.birdlife.org/species/factsheet/great-bustard-otis-tarda/refs', 'Birincil', 'B', 'Künye BirdLife kaynakça sayfasından görüldü; makale açılmadı.'),
 (41, 'Alt tür (O. t. tarda) ve Türkiye için kırmızı liste değerlendirmesi', "Cambridge Core makalesi: Türkiye'de ürüyen Great Bustard popülasyonlarının Kırmızı Liste değerlendirmesi", 'https://www.cambridge.org/core/product/0963D1A3655A1417BB929B1F9F1F6842/core-reader', 'Birincil', 'B', 'Dergi ve yazar bilgisi görünen parçada yoktu.'),
 (42, '—', 'Kaynak bulunamadı', '', '—', '—', 'Bu çalışmada iki ayrı arama turunda kaynak bulunamadı; PDF değeri korundu.'),
 (43, 'IUCN (NT), endemizm (Van Gölü havzası)', 'Genetic diversity and population structure of Tarek (Alburnus tarichi), an endemic species to the Lake Van basin, Turkey. Aquatic Living Resources (EDP Sciences, 2021). doi:10.1051/alr/2021005', 'https://www.alr-journal.org/10.1051/alr/2021005', 'Birincil', 'A', "Metin görüldü: 'endemic to the Lake Van basin' (Van, Bitlis); 'Near Threatened on the IUCN Red List (Freyhof, 2014)'. Yazar adları görünen parçada yoktu."),
 (43, 'IUCN künyesi', 'Freyhof, J. (2014). Alburnus tarichi. The IUCN Red List of Threatened Species: e.T4375A19222678. doi:10.2305/IUCN.UK.2014-1.RLTS.T4375A19222678.en', 'https://doi.org/10.2305/IUCN.UK.2014-1.RLTS.T4375A19222678.en', 'Birincil', 'B', 'Boletim do Instituto de Pesca 50: e822 (2024) kaynakçasında görüldü; IUCN sayfası doğrudan açılmadı.'),
 (44, 'IUCN (LC)', 'BirdLife International (2024). Species factsheet: Caspian Snowcock Tetraogallus caspius. IUCN geçmişi: 2000-2016 yıllarında LC / Lower Risk-LC.', 'https://datazone.birdlife.org/species/factsheet/caspian-snowcock-tetraogallus-caspius/details', 'Birincil', 'A', 'Sayfa içeriği görüldü.'),
 (44, 'Yayılış (Bolkar)', 'BirdLife International (2024). Important Bird Area factsheet: Bolkar Mountains (Türkiye) — Caspian Snowcock LC, resident, 30–50 breeding pairs (1998).', 'https://datazone.birdlife.org/site/factsheet/bolkar-mountains-iba-türkiye/details', 'Birincil', 'A', "Sayfa içeriği görüldü. Endemik değil: Kafkasya'da da yaşar (BirdLife Caucasus EBA, datazone.birdlife.org/eba/factsheet/87)."),
 (45, 'IUCN (NT)', 'UNEP/CMS/RAPTORS/MOS3/Report/Annex VI/Rev.1 — Raptors MOU Action Plan, Category 1: küresel IUCN Kırmızı Liste durumları (2022) — Gypaetus barbatus NT', 'https://www.cms.int/sites/default/files/document/Raptors_MOS3_report_Annex%206%20Action%20PlanRev1_EN_0.pdf', 'Birincil', 'A', 'PDF içeriği görüldü: Bearded Vulture NT (Akdeniz bölgesinde EN).'),
 (46, 'Endemizm, Türkçe ad, yayılış (Van–Ağrı), IUCN (LC), EN önerisi', "Akman, B., Yıldız, M. Z., İğci, N., Tel, A. Z., Adızel, Ö., Bulum, E., Göçmen, B. (2016). Van Kertenkelesi Darevskia sapphirina'nın Bazı Ekolojik Özellikleri [Some Ecological Features of Van Lizard]. ADYÜTAYAM Dergisi 4(1): 20–32 (1 Haziran 2016).", 'https://dergipark.org.tr/en/pub/adyutayam/article/906397', 'Birincil', 'A', "Makale görüldü: 'Türkiye'ye endemik'; Van (Erciş: Ulupamir, Köycük, Evbeyli) ve Ağrı yeni lokaliteleri; IUCN LC, yazarlar EN B2b(i) önerir."),
 (46, 'IUCN (LC, 2009)', 'Kaska, Y., Kumlutaş, Y., Avcı, A., Üzüm, N., Yeniyurt, C., Akarsu, F. (2009). Darevskia sapphirina. The IUCN Red List of Threatened Species 2009: e.T164770A5924778. doi:10.2305/IUCN.UK.2009.RLTS.T164770A5924778.en', 'https://species.wikimedia.org/wiki/Darevskia_sapphirina', 'İkincil', 'A', "Künye Vikispecies/Vikipedi kayıtlarında görüldü; tip yeri: Van/Ağrı il sınırı, Erciş'in 30 km KB'sı. IUCN sayfası doğrudan açılmadı."),
 (46, 'Van ili herpetofauna envanteri', 'Yıldız, M. Z., İğci, N., Akman, B. (2021). Herpetofaunal inventory of Van Province, eastern Anatolia, Turkey. Journal of Threatened Taxa 13(2): 17670–17683. doi:10.11609/jott.6959.13.2.17670-17683', 'https://threatenedtaxa.org/index.php/JoTT/article/view/6959', 'Birincil', 'A', 'Künye görüldü (Van ili amfibi ve sürüngenleri).'),
 (47, 'IUCN (LC, 2021; 2015–16: NT), yayılış, nüfus (45.000–73.000 birey)', 'BirdLife International (2024). Species factsheet: Armenian Gull Larus armenicus. Downloaded from datazone.birdlife.org 22/12/2024. Red List geçmişi: 2021 LC; 2016, 2015 NT (A2ab+3b+4ab).', 'https://datazone.birdlife.org/species/factsheet/armenian-gull-larus-armenicus/details', 'Birincil', 'A', "Sayfa görüldü: Türkiye'de üreyen nüfus kararlı, Avrupa nüfusunun ~%44'ü; alanlar: Van Plains, Çıldır Gölü, Tuz Gölü, Keban, Karakaya vb. Endemik değil."),
 (47, "Türkiye'deki üreme alanları", 'BirdLife International (2024). Important Bird Area factsheets (Türkiye): Van Plains (500 çift), Çıldır Lake (1.100 çift), Tuz Lake (450–600 çift)', 'https://datazone.birdlife.org/site/factsheet/van-plains-iba-türkiye/details', 'Birincil', 'A', 'Sayfalar görüldü (Van Plains; Çıldır Lake: https://datazone.birdlife.org/site/factsheet/çıldır-lake-iba-türkiye/details; Tuz Lake: https://datazone.birdlife.org/site/factsheet/tuz-lake-iba-türkiye/details).'),
 (47, 'Türkçe ad (Van Gölü Martısı), yayılış (Gürcistan, Ermenistan, Türkiye, İran)', "Birds of the World (HBW/Lynx; Cornell): Armenian Gull Larus armenicus — Turkish: Van Gölü Martısı; 2021'de LC'ye düşürüldü", 'https://hbw.com/species/armenian-gull-larus-armenicus', 'İkincil', 'A', 'Sayfa görüldü.'),
 (48, '—', 'Kaynak bulunamadı', '', '—', '—', 'Bu çalışmada iki ayrı arama turunda kaynak bulunamadı; PDF değeri korundu.'),
 (49, 'IUCN (EN), yayılış (Fırat ve Dicle havzaları), endemik değil', 'Taskavak, E., Atatür, M. K., Ghaffari, H., Meylan, P. A. (2016). Rafetus euphraticus (Daudin 1801) – Euphrates Softshell Turtle. Chelonian Research Monographs (Conservation Biology of Freshwater Turtles and Tortoises) 5, Account 098', 'https://iucn-tftsg.org/rafetus-euphraticus-098/', 'Birincil', 'A', 'Sayfa görüldü: IUCN 2015 Red List: Endangered (EN A1ac+2c; 1996 değerlendirmesi); yalnızca Fırat–Dicle havzalarında (Türkiye, Suriye, Irak, GB İran).'),
 (49, 'IUCN künyesi (EN)', 'Ghaffari, H., Taskavak, E., Türkozan, O., Mobaraki, A. (2017). Rafetus euphraticus. IUCN Red List of Threatened Species 2017: e.T19070A1956551. doi:10.2305/IUCN.UK.2017-3.RLTS.T19070A1956551.en (Vikipedi atfı)', 'https://en.wikipedia.org/wiki/Euphrates_softshell_turtle', 'İkincil', 'A', 'Sayfa görüldü; IUCN sayfası doğrudan açılmadı.'),
 (50, "IUCN (EN, 2018'den beri; ölçüt D)", 'BirdLife International (2024). Species factsheet: Northern Bald Ibis Geronticus eremita. Downloaded from datazone.birdlife.org 30/12/2024. Kategori: EN (Criteria D).', 'https://datazone.birdlife.org/species/factsheet/northern-bald-ibis-geronticus-eremita/summary', 'Birincil', 'A', 'Sayfa görüldü.'),
 (50, 'IUCN CR→EN (2018), Birecik yarı-yabani popülasyon', 'Çakmak, E., Akın Pekşen, Ç., Boran, B., Hatipoğlu, T., Bilgin, C. C. (2025). High nuclear genetic diversity of Birecik semi-wild population of endangered Bald Ibis (Geronticus eremita) from Turkey. Avian Conservation and Ecology 20(1): 16. doi:10.5751/ACE-02835-200116', 'https://ace-eco.org/vol20/iss1/art16', 'Birincil', 'A', "Metin görüldü: 'Since 2018 … classified as Endangered (BirdLife International 2018)'; Birecik (Şanlıurfa) yarı-yabani popülasyon."),
 (50, 'IUCN CR→EN (2018), tarihsel yayılış (Orta Doğu)', 'Böhm, C., Bowden, C. G. R., Seddon, P. J. (2020). The northern bald ibis Geronticus eremita: history, current status and future perspectives. Oryx (Cambridge University Press), doi:10.1017/S0030605320000198', 'https://cambridge.org/core/services/aop-cambridge-core/content/view/S0030605320000198', 'Birincil', 'A', "Metin görüldü: 'recently recategorized … from Critically Endangered to Endangered'; Orta Doğu, Kuzey Afrika ve Avrupa'da tarihsel yayılış. Cilt/sayfa bilgisi görünen parçada yoktu."),
 (50, 'Birecik koruma tesisi, endemik değil', "Daily Sabah (2021, 22 Şubat). Endangered Northern Bald Ibis birds released into wild in Turkey (Birecik, Şanlıurfa; IUCN 2018'de CR→EN)", 'https://www.dailysabah.com/life/environment/endangered-northern-bald-ibis-birds-released-into-wild-in-turkey', 'İkincil', 'A', "Haber metni görüldü: Birecik'te 278 birey doğaya bırakıldı."),
 (51, 'IUCN (VU)', 'UNEP/CMS/RAPTORS/MOS3/Report/Annex VI/Rev.1 — Raptors MOU Action Plan, Category 1: küresel IUCN Kırmızı Liste durumları (2022) — Aquila heliaca VU', 'https://www.cms.int/sites/default/files/document/Raptors_MOS3_report_Annex%206%20Action%20PlanRev1_EN_0.pdf', 'Birincil', 'A', 'PDF içeriği görüldü: Eastern Imperial Eagle VU.'),
 (52, 'Endemizm [E], tip yeri (Van, Çatak Deresi), Dicle havzası', "Çiçek, E., Sungur, S., Fricke, R., Seçer, B. (2023). Freshwater lampreys and fishes of Türkiye; an annotated checklist, 2023. Turkish Journal of Zoology 47(6): 324–468 (Salmo tigridis Turan, Kottelat & Bektaş, 2011 [E] 'Tigris trout')", 'https://treatment.plazi.org/GgServer/html/03F3D57FED27FF97FD5BFA130116FA3F', 'Birincil', 'A', "Plazi işlemi görüldü: Dicle Nehri üst kolları, Van ili; muhtemelen İran'da da. Kategori satırı görünen parçada kesikti."),
 (52, 'IUCN (DD)', 'FishBase: Salmo tigridis — IUCN Red List: DD', 'https://fishbase.se/summary/66235', 'İkincil', 'B', 'FishBase DD kaydı önceki aramada görüldü; bu turda yeniden açılmadı.'),
 (53, 'IUCN (LC, 2021), geniş yayılış (endemik değil)', 'Nuridjanov, D., Munkhbayar, K., Giri, V. vd. (2021). Macrovipera lebetina. The IUCN Red List of Threatened Species 2021: e.T157295A750117. doi:10.2305/IUCN.UK.2021-3.RLTS.T157295A750117.en (Vikispecies atfı; yazar listesi parçada kısmen görüldü)', 'https://species.wikimedia.org/wiki/Macrovipera_lebetina?uselang=tg', 'İkincil', 'A', 'Künye görüldü: Least Concern; IUCN sayfası doğrudan açılmadı.'),
 (53, 'IUCN (LC) ve Türkiye yayılışı (güney, güneydoğu, doğu, kuzeydoğu)', 'Doğa Bilimleri Dergisi (Turkish Journal of Nature Science) 13(4): 1–4 (2024). Exceptional Winter Activity Record from Blunt-nosed Viper (Macrovipera lebetinus) in Türkiye. doi:10.46810/tdfd.1436083', 'https://dergipark.org.tr/en/download/article-file/3724879', 'Birincil', 'A', "Metin görüldü: 'listed as Least Concern (LC) on the IUCN Red List'; 'generally distributed in the south, southeast, east, and northeast of Türkiye'; 'locally threatened'. Yazar adları görünen parçada yoktu."),
 (53, 'Türkiye lokaliteleri (Anamur, Silifke, Adana, Hatay, Gaziantep, Şanlıurfa, Diyarbakır, Elazığ, Siirt, Iğdır…)', 'Coşkun, Y. & Coşkun, M. (2011). New locality records of blunt-nosed viper, Macrovipera lebetina obtusa in central Anatolia, Turkey (Serpentes: Viperidae). Cumhuriyet Üniversitesi Fen Fakültesi Fen Bilimleri Dergisi 32(2): 22–26', 'https://dergipark.org.tr/en/download/article-file/48830', 'Birincil', 'A', "Makale metni görüldü (kaynakça sayfa aralığı yaklaşık; sayfa 22–26 makale başlığındaki numaralara göre). Alt tür obtusa 'yerel olarak tehlike altında' denir."),
 (53, 'Geniş yayılış, alt türler', "Vikipedi: Macrovipera lebetinus (IUCN 3.1 Least Concern); EUNIS: Levant viper — Avrupa'da LC", 'https://en.wikipedia.org/wiki/Macrovipera_lebetinus', 'İkincil', 'A', 'Sayfa görüldü.'),
 (54, 'IUCN (VU, 2023), yayılış (Fırat–Dicle; Türkiye, Suriye, Irak, İran), endemik değil', 'Çiçek, E., Jawad, L., Eagderi, S., Esmaeili, H. R., Mouludi-Saleh, A., Sungur, S., Fricke, R. (2023). Freshwater fishes of Iraq: a revised and updated annotated checklist — 2023. Zootaxa 5357(1): 1–49 (Luciobarbus esocinus, s. 16). doi:10.11646/zootaxa.5357.1.1', 'https://treatment.plazi.org/GgServer/html/D65887E4FFA4FF8A98C8D216FEE1FA1D', 'Birincil', 'A', "Plazi işlemi görüldü: 'Pike barbel'; IUCN VU (2023); Euphrates ve Tigris sistemleri (Turkey, Syria, Iraq, Iran). 'Barbus esocinus' → geçerli ad Luciobarbus esocinus (Çiçek vd. 2023, TJZ 47(6), s. 365 kaydında eşanlam notu)."),
 (54, 'Kategori, İran yayılışı', 'Sayyadzadeh, G. & Esmaeili, H. R. (2024). Freshwater lamprey and fishes of Iran: Reappraisal and updated checklist — Luciobarbus esocinus: IUCN VU', 'https://zenodo.org/records/14959926', 'Birincil', 'A', 'Zenodo kaydı görüldü: IUCN VU.'),
 (55, 'IUCN (küresel NT; Akdeniz bölgesi VU), yayılış', 'UNEP/CMS/COP15/Doc.30.2.2 (17 Ekim 2025). Proposal for the inclusion of the striped hyena (Hyaena hyaena) on Appendix I and II of the Convention (Tacikistan ve Özbekistan önerisi).', 'https://www.cms.int/sites/default/files/document/2025-11/cms_cop15_doc.30.2.2_listing-proposal-striped-hyena_e_0.pdf', 'Birincil', 'A', "PDF içeriği görüldü: IUCN (2020) küresel NT, Akdeniz bölgesinde VU; yayılış Suriye üzerinden Türkiye ve Irak'a bağlantılı. Endemik değil."),
 (55, "Türkiye'deki yayılış (Güneydoğu ve Batı Anadolu), durum", 'Çoğal, M., İlemin, Y., Sözen, M. (2021). Status and distribution of the Striped Hyaena, Hyaena hyaena, in Turkey: an updated assessment (Carnivora: Mammalia). Turkish Journal of Zoology 45(2): 131–141. doi:10.3906/zoo-2007-8', 'https://journals.tubitak.gov.tr/zoology/vol45/iss2/6/', 'Birincil', 'A', "Özet görüldü: Türkiye'de iki parça: Batı Anadolu'da son derece tehdit altındaki relikt populasyon, Güneydoğu'da (Hatay dahil) daha büyük populasyon; son 3–4 on yılda yayılışın yaklaşık yarısı kaybedildi."),
 (55, 'Güneydoğu Anadolu (Birecik) saha çalışması', 'Rufford Foundation: Tezel, Ş. B. — Community-Led Conservation of the Striped Hyena (Hyaena hyaena) in Southeastern Anatolia, Türkiye (proje sayfası)', 'https://www.rufford.org/projects/seyma-beril-tezel/community-led-conservation-of-the-striped-hyena-hyaena-hyaena-in-southeastern-anatolia-t%C3%BCrkiye/', 'İkincil', 'A', 'Sayfa görüldü: Birecik (Şanlıurfa) bölgesinde kamera tuzağı kayıtları.'),
]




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

# --- 3. doğrulama turu: kaynakları açılıp künyeleri görülen nihai değerler ---
_duz(1, {"iucn": "VU", "endemik": False},
     "IUCN 2009: VU (EN değil). Gürcistan ve KD Türkiye'ye kısıtlıdır; Türkiye'ye endemik değil. Türkiye'deki bazı popülasyonlar Amphibian Species of the World'de M. djanaschvilii olarak ayrılır (taksonomik tartışma).",
     ["Artvin", "Rize", "Trabzon", "Giresun", "Ordu", "Gümüşhane", "Bayburt", "Kars"])
_duz(2, {"iucn": "LC", "endemik": False},
     "IUCN: LC (EN değil). Marmara ve Karadeniz havzaları; Türkiye'ye endemik değil. FishBase Kalaycı vd. 2018'e dayanarak S. trutta ile eş tür olabileceğini belirtir. 'Karadeniz Somonu' için birincil kaynak bulunamadı.")
_duz(3, {"iucn": "NT", "endemik": True},
     "IUCN: NT (EN değil); Türkiye endemiği (KB ve KD Anadolu kıyı kuşağı). Kaynaklı kayıtlar: Sakarya (tip yeri), Bolu, Zonguldak, Bursa, Ordu, Trabzon ve KD Anadolu'da bir vadi.",
     ["Sakarya", "Bolu", "Zonguldak", "Bursa", "Ordu", "Trabzon"])
_duz(4, {"ad": "Sivri Sümbül", "bolge": "İç Anadolu", "endemik": True},
     "Türkiye endemiği; kaynaklı kayıt Sivas (Karadeniz/Kaçkar'da değil). Türkçe adı Sivri Sümbül.",
     ["Sivas"])
_duz(5, {"endemik": True},
     "Abant Gölü (Bolu) endemiği; IUCN VU (Çiçek vd. 2023 listesi). Bazı yazarlar S. trutta'nın sinonimi sayar.")
_duz(6, {"bolge": "Akdeniz", "iucn": "LC", "endemik": False},
     "BirdLife: LC (2016 ve 2024). Kaynaklı alanlar Antalya ve Bolkar Dağları (Mersin–Niğde); Kafkasya'da da yaşar, endemik değil. 'Doğu Karadeniz Sıvacısı' standart ad değildir.",
     ["Antalya", "Mersin", "Niğde"])
_duz(7, {"iucn": "LC", "endemik": False},
     "Tür düzeyinde IUCN 2021: LC. Alt tür R. r. asiatica KD Türkiye ve Gürcistan'da yaşar (endemik değil) ve araştırmacılarca 'tehlikede' nitelenir (Ambarlı & Ambarlı 2022); IUCN alt tür değerlendirmesi bulunamadı.",
     ["Artvin", "Rize"])
_duz(8, {"endemik": True},
     "Türkiye endemiği; yalnızca Çatalca Yarımadası (İstanbul). Habitat kaybı tehdidi kaynaklı. IUCN/ulusal kategori (PDF: CR) kaynakla doğrulanamadı.",
     ["İstanbul"])
_duz(10, {"bolge": "Akdeniz", "iucn": "VU", "endemik": False},
     "IUCN küresel kategori 2023'te VU (Doğu Akdeniz alt popülasyonu EN). Kaynaklı alanlar: Gökova Körfezi (Muğla), Olimpos–Beydağları (Antalya), Silifke–Erdemli kıyıları (Mersin); Marmara'nın ana yayılış alanı olduğu kaynaklarda görülmedi.",
     ["Muğla", "Antalya", "Mersin"])
_duz(11, {"endemik": True},
     "IUCN 2011: EN. Anadolu'ya endemik (Kazdağları, Uludağ, Batı Karadeniz popülasyonları); Vikipedi yalnızca Kaz Dağı der, Usta & Tavşanoğlu (2023) daha geniş yayılış verir.",
     ["Çanakkale", "Balıkesir", "Bursa"])
_duz(12, {"ad": "Karadeniz Muturu", "bil": "Phocoena phocoena relicta", "bolge": "Karadeniz", "iucn": "EN", "endemik": False},
     "'Marmara Yunusu' standart ad değildir; tür Mutur'dur. Alt tür relicta (Karadeniz) IUCN'de EN (Birkun & Frantzis 2008); alt tür Karadeniz'e endemiktir (Türkiye'ye değil). Marmara popülasyonu ayrı yönetim birimi olarak tartışılır (Tonay vd.). İl listesi yaklaşıktır.")
_duz(13, {"bil": "Galanthus plicatus subsp. byzantinus", "endemik": True, "iucn": "LC"}, 
     "TÜBİTAK posteri ve Tuncay & Akalın Urusak (2018) alt tür byzantinus'u İstanbul ve çevresine endemik sayar. IUCN LC bilgisi tür düzeyindedir; alt türün kategorisi görülmedi.",
     ["İstanbul"], durum=B)
_duz(15, {"ad": "Beyşehir Kurbağası", "bolge": "Akdeniz", "iucn": "VU", "endemik": True},
     "Göller Bölgesi endemiği (Konya, Isparta, Denizli, Burdur, Afyon). IUCN: 2009'da NT, 2023'te VU (IUCN SSC ASG). Sinsch vd. (2023) türün P. bedriagae'nin sinonimi olduğunu savunur. 'Türk Su Kurbağası' adı kaynaklarda yoktur; PDF'teki 'Marmara' bölgesi desteklenmedi.",
     ["Konya", "Isparta", "Denizli", "Burdur", "Afyon"])
_duz(16, {"iucn": "EN", "endemik": False},
     "Alt tür (P. p. tulliana/saxicolor) için IUCN EN gösterilir (Vikipedi; Jacobson vd. 2016: Fars parsı EN). PDF'teki CR için küresel kaynak bulunamadı. Türkiye'de güney ve batıda (Akdeniz/Ege) kayıt vardır; endemik değil.",
     ["Muğla", "Antalya"])
_duz(17, {"bil": "Ophrys lycia", "bolge": "Akdeniz", "endemik": True},
     "Bilimsel ad Ophrys lycia; yalnızca Kaş (Antalya). CR kategorisi yalnızca basında 'IUCN kritik tehlikede' diye geçer; IUCN kaydı doğrulanamadı.",
     ["Antalya"], durum=B)
_duz(18, {"bolge": "Akdeniz", "iucn": "CR", "endemik": True},
     "Türkiye endemiği, yalnızca Antalya; Bülbül & Özkan (2021) IUCN CR (Kaska vd. 2017) der. 2023'te tür düzeyi IUCN değerlendirmesi (e.T112693185A112694368) yayımlanmıştır; kategorisi bu çalışmada görülemedi.")
_duz(19, {"ad": "Milas Lalesi", "bil": "Tulipa cinnabarina subsp. toprakii", "bolge": "Ege", "endemik": True},
     "PDF'teki ad doğrudur: 'Milas Lâlesi' T. cinnabarina subsp. toprakii'nin Türkçe adıdır (Eker vd. 2016, PhytoKeys 69). Batı Anadolu endemiği, tip yeri Milas (Muğla). CR, makale yazarlarının IUCN ölçütlerine göre önerisidir; resmî Kırmızı Liste girişi doğrulanmadı.",
     ["Muğla"])
_duz(21, {"bolge": "Akdeniz", "iucn": "LC", "endemik": False},
     "Türkiye'deki doğal popülasyon yalnızca Düzlerçamı'nda (Antalya) kalmıştır ve Türkiye için CR/EN/VU kategorili türler arasında sayılır (Ünal vd. 2022). Küresel IUCN kategorisinin LC olduğu bilgisi IUCN sayfasından görülemedi.",
     ["Antalya"], durum=B)
_duz(23, {"bil": "Zamenis hohenackeri (syn. Elaphe hohenackeri)", "bolge": "Doğu Anadolu", "iucn": "LC", "endemik": False},
     "Geniş yayılışlı tür (Ermenistan, Azerbaycan, Gürcistan, İran, Irak, Suriye, Türkiye vb.); endemik değil. Kaynaklı Türkiye kayıtları Ağrı/Ararat bölgesindedir; alt tür Z. h. lyciensis GB Türkiye'de tanımlanmıştır. EUNIS dünya kategorisi LC. 'Büyük Menderes Yılanı' adı ve VU kategorisi kaynaklarda yok.",
     ["Ağrı", "Muğla"])
_duz(24, {"endemik": True},
     "Batı Toroslar'da (Antalya, Kohu Dağı) yaşayan Türkiye endemiği; IUCN CR (Zinenko vd. 2016; Reptile Database).")
_duz(25, {"endemik": True},
     "Bolkar Dağları'na (Niğde, Mersin) yerel endemik; IUCN EN (1996), CR (2008). Taksonomik olarak R. macrocnemis'in alt türü/sinonimi sayılabilir.")
_duz(26, {"iucn": "DD", "endemik": True},
     "Türkiye endemiği olarak tanımlanır (Silifke–Erdemli, Mersin); IUCN 2019: DD (eskiden CR). Matur vd. olası insan aracılı introdüksiyon hipotezini tartışır; 'endemik' ifadesi tartışmalıdır.")
_duz(27, {"ad": "Sultan Sazlığı Dişli Sazancığı", "bolge": "İç Anadolu", "endemik": True},
     "A. (Anatolichthys) danfordii Kızılırmak havzasına (Sultan Sazlığı, Kayseri) endemiktir; IUCN CR. Göksu Deltası ile ilgisi yoktur. Türkçe ad kaynaklarda bulunamadığı için çeviri olarak önerilmiştir.")
_duz(28, {"iucn": "LC", "endemik": False},
     "Küresel IUCN: VU (A2b); Akdeniz alt popülasyonu LC (Casale & Tucker 2015). Türkiye'deki yuvalama alanları Akdeniz alt popülasyonuna aittir; endemik değil.")
_duz(29, {"endemik": True},
     "Türkiye endemiği; kaynaklı kayıtlar Sütçüler (Isparta) ve Göller Yöresi. 'Silifke Kekiği' adı ve PDF'teki EN kategorisi kaynaklarda bulunamadı.",
     ["Isparta", "Antalya"], durum=B)
_duz(32, {"iucn": "NT"},
     "IUCN: NT (VU değil; Candan 2022, Kurnaz 2022). Hatay (S. i. infraimmaculata), Adana–Mersin–Malatya (orientalis), Bitlis–Erzincan (semenovi) ve yeni kayıt Konya. 'Hatay Semenderi' adı kaynaklarda yoktur.",
     ["Hatay", "Adana", "Mersin", "Malatya", "Bitlis", "Erzincan", "Konya"])
_duz(33, {"endemik": True},
     "Dünyada yalnızca Gölbaşı (Ankara) civarında yetişen Türkiye endemiği; IUCN CR (ODTÜ tezleri; ÇŞB raporu).")
_duz(34, {"bil": "Vuralia turcica (syn. Thermopsis turcica)", "bolge": "Ege", "endemik": True},
     "Türkiye endemiği; Eber Gölü güneyi ve Akşehir Gölü güneybatısı (Afyonkarahisar sınırları). Afyonkarahisar idari olarak Ege Bölgesi'ndedir. CR (Cenkci vd. 2012).",
     ["Afyon"])
_duz(37, {"bolge": "Akdeniz", "iucn": "NE", "endemik": True},
     "Eğirdir ve Kovada havzası ile Köprüçay/Aksu kaynaklarına endemik; resmî IUCN kategorisi NE (FishBase). Freyhof vd. (2025) el kitabı VU önerir. PDF'teki 'Konya Dişli Sazancığı' adı ve CR kaynakla desteklenmedi (İngilizce adı Eğirdir killifish).",
     ["Isparta", "Konya", "Antalya"])
_duz(38, {"endemik": True},
     "Alt tür Konya Bozdağ'a endemiktir; IUCN alt tür EN (Michel & Ghoddousi 2020), tür düzeyinde NT; eski bir tez VU der.")
_duz(39, {"endemik": True},
     "Türkiye (Orta/Kuzey Anadolu) endemiği. IUCN kategorisi (PDF: VU) kaynakla doğrulanamadı; IUCN Türkiye Bitki Kırmızı Liste Otoritesi raporları endemik bitkilerin yayımlanmış değerlendirmesinin henüz olmadığını belirtir.",
     ["Ankara"], durum=K)
_duz(40, {"ad": "Anadolu Benekli Semenderi", "bolge": "Doğu Anadolu", "endemik": True},
     "IUCN 2009: VU; Türkiye endemiği; Doğu ve Güneydoğu Anadolu'dan 32 yeni lokalite (Yıldız vd. 2018). 'İç Anadolu Semenderi' adı kaynaklarda yok; makale girişi yayılışı 'orta Anadolu'dan' başlatır (cümle kesik görüldü).",
     ["Elazığ", "Malatya", "Bingöl", "Bitlis", "Van", "Siirt", "Batman", "Diyarbakır", "Adıyaman"])
_duz(41, {"iucn": "EN", "endemik": False},
     "BirdLife/IUCN 2023: EN (A3cd+4cd); Avrasya'da yayılır, endemik değil.")
_duz(43, {"iucn": "NT", "endemik": True},
     "IUCN: NT (Freyhof 2014); Van Gölü havzasına (Van, Bitlis) endemik.",
     ["Van", "Bitlis"])
_duz(44, {"iucn": "LC", "endemik": False},
     "BirdLife: LC; Kafkasya, İran ve Türkiye'de yaşar, endemik değil. Kaynaklı alan Bolkar Dağları (Mersin–Niğde); Ağrı/Van kayıtları bu çalışmada kaynakla görülmedi.",
     ["Ağrı", "Van", "Mersin", "Niğde"])
_duz(46, {"iucn": "LC", "endemik": True},
     "Türkiye endemiği (Van Gölü kuzeyi, Van–Ağrı il sınırı); IUCN 2009: LC. Akman vd. (2016) EN olması gerektiğini önerir.",
     ["Van", "Ağrı"])
_duz(47, {"iucn": "LC", "endemik": False},
     "BirdLife 2021: LC (2015–16'da NT idi). Gürcistan, Ermenistan, Türkiye ve İran'da ürer; Türkiye'de Van Ovası, Çıldır Gölü ve Tuz Gölü kolonileri bilinir.",
     ["Van", "Ardahan", "Aksaray"])
_duz(50, {"endemik": False},
     "IUCN: EN (2018'de CR'den düşürüldü; BirdLife 2024). Birecik (Şanlıurfa) yarı-yabani popülasyonu; endemik değil.",
     ["Şanlıurfa"])
_duz(52, {"bolge": "Doğu Anadolu", "iucn": "DD", "endemik": True},
     "Çiçek vd. (2023) Türkiye endemiği [E] olarak verir; tip yeri Van (Çatak Deresi), Dicle havzasının üst kolları. IUCN: DD (FishBase).",
     ["Van"])
_duz(53, {"iucn": "LC", "endemik": False},
     "IUCN 2021: LC (VU değil). Güney, güneydoğu, doğu ve kuzeydoğu Türkiye'de bulunur; Kuzey Afrika'dan Keşmir'e geniş yayılışlıdır.",
     ["Şanlıurfa", "Diyarbakır", "Siirt", "Gaziantep"])
_duz(54, {"endemik": False},
     "IUCN 2023: VU; Fırat–Dicle sistemi (Türkiye, Suriye, Irak, İran); endemik değil. Geçerli ad Luciobarbus esocinus; 'Güneydoğu Anadolu Sazanı' adı kaynaklarda yok (İngilizce: pike barbel).")
_duz(55, {"endemik": False},
     "IUCN küresel NT (2020), Akdeniz bölgesinde VU; Türkiye'de Batı Anadolu'da relikt, Güneydoğu'da daha büyük popülasyon (Çoğal vd. 2021).",
     ["Şanlıurfa", "Hatay"])
for _n in (14, 30, 31, 45, 51):
    pass
DOGRULANDI[20] = ("IUCN: EN ve yayılış yalnızca GB Türkiye + Rodos (Muğla Köyceğiz–Dalyan çekirdek) — tablo doğru; 'endemik: Hayır' Türkiye'ye tek başına endemik olmadığı için doğrudur.", "")
ILLER[20] = ["Muğla", "Aydın", "Antalya", "Isparta", "Burdur"]
DOGRULANDI[22] = ("IUCN: NT; ana popülasyonlar Girit'te, Datça ve Kumluca–Karaöz'de küçük stantlar — tablo doğru.", "")
ILLER[22] = ["Muğla", "Antalya"]
DOGRULANDI[49] = ("IUCN: EN; yayılış yalnızca Fırat–Dicle havzaları (Türkiye, Suriye, Irak, GB İran) — tablo doğru.", "")
SUPHELI.update({
    4: "IUCN/ulusal kategori (PDF: VU) kaynakla görülmedi.",
    8: "IUCN/ulusal kategori (PDF: CR) kaynakla doğrulanamadı.",
    13: "Alt türün IUCN kategorisi görülmedi (tür düzeyi LC).",
    17: "CR kategorisi yalnızca basında; IUCN kaydı görülmedi.",
    21: "Küresel IUCN kategorisi IUCN sayfasından görülmedi.",
    29: "IUCN kategorisi (PDF: EN) ve 'Silifke Kekiği' adı görülmedi.",
    39: "IUCN kategorisi (PDF: VU) görülmedi.",
    35: "Bu çalışmada iki arama turunda kaynak bulunamadı: ad, bölge, kategori doğrulanamadı.",
    36: "Bu çalışmada iki arama turunda kaynak bulunamadı: ad, bölge, kategori doğrulanamadı.",
    42: "Bu çalışmada iki arama turunda kaynak bulunamadı: ad, bölge, kategori doğrulanamadı.",
    48: "Bu çalışmada iki arama turunda kaynak bulunamadı: ad, bölge, kategori doğrulanamadı.",
})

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
IL_KOORD["Ardahan"] = (41.1105, 42.7022)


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
        "**Doğrulama düzeyi:** **A** = kaynak sayfası/PDF/özeti bu çalışmada açılıp künye ve ilgili iddia görüldü • "
        "**B** = künye yalnızca başka bir kaynağın atıf listesinde görüldü, kaynağın kendisi açılmadı • **—** = kaynak bulunamadı. "
        "IUCN sayfalarının kendisi doğrudan açılamadığı için IUCN kategorileri ikincil kayıtlar (BirdLife, Vikipedi, FishBase, makale atıfları) üzerinden "
        "doğrulandı; jüriye sunmadan önce her tür için iucnredlist.org sayfasına bakın. Bazı kaynaklarda yazar listesi, cilt veya yıl bilgisi görünen "
        "parçada yoktu; bu durum 'Not' sütununda belirtilmiştir.")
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
