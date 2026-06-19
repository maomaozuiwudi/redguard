"""RedGuard引擎 — 跨境合规检测，AC自动机+规则库"""
from collections import deque

class ACAutomaton:
    def __init__(self):
        self.trie = [{}]; self.fail = [0]; self.out = [[]]
    def add_word(self, word, category, severity, info):
        node = 0
        for ch in word.lower():
            if ch not in self.trie[node]:
                self.trie[node][ch] = len(self.trie)
                self.trie.append({}); self.fail.append(0); self.out.append([])
            node = self.trie[node][ch]
        self.out[node].append((word, category, severity, info))
    def build(self):
        q = deque()
        for ch, nxt in self.trie[0].items(): self.fail[nxt] = 0; q.append(nxt)
        while q:
            r = q.popleft()
            for ch, nxt in self.trie[r].items():
                q.append(nxt); f = self.fail[r]
                while f and ch not in self.trie[f]: f = self.fail[f]
                self.fail[nxt] = self.trie[f].get(ch, 0)
                self.out[nxt].extend(self.out[self.fail[nxt]])
    def search(self, text):
        node = 0; results = []
        for ch in text.lower():
            while node and ch not in self.trie[node]: node = self.fail[node]
            node = self.trie[node].get(ch, 0)
            if self.out[node]:
                results.extend(self.out[node])
        return results

# ── 合规规则库 v2：材质/成分/品类 → 各国出关条例 ──
RULES = {
    # ═══════════════════════════════════════
    # 濒危物种 (CITES) — 国际公约，全球适用
    # ═══════════════════════════════════════
    "CITES濒危物种": [
        ("ivory", "象牙", "严重", "CITES Appendix I — 全球禁止商业贸易。美国《濒危物种法》刑事处罚。欧盟Council Regulation 338/97全面禁止。英国/澳/加/新/马均零容忍。罚款可达$250,000+监禁。"),
        ("elephant ivory", "象象牙", "严重", "同上。中国2018年起全面禁贸。任何含象牙制品不得进出口。"),
        ("rhino horn", "犀牛角", "严重", "CITES Appendix I。全球绝对禁贸。任何形式均属违法。"),
        ("tiger bone", "虎骨", "严重", "CITES Appendix I。全部虎制品禁贸。美国《犀牛和虎保护法》。"),
        ("tiger", "虎制品", "严重", "虎骨/虎皮/虎鞭等一切虎制品全球禁贸。"),
        ("leopard", "豹皮", "严重", "CITES Appendix I。豹皮及制品全球禁贸。"),
        ("tortoiseshell", "玳瑁", "严重", "CITES Appendix I。玳瑁壳(bekko)制品禁贸。日本曾为主要市场现已禁止进口。"),
        ("hawksbill", "玳瑁", "严重", "同上。玳瑁海龟制品。"),
        ("coral", "珊瑚", "注意", "红珊瑚Corallium spp.受CITES Appendix III管制需出口许可。黑珊瑚Appendix II。普通珊瑚装饰品需核查物种。"),
        ("red coral", "红珊瑚", "严重", "CITES Appendix III。中国/日本/美国均需出口许可证+来源证明。"),
        ("rosewood", "红木/花梨木", "严重", "CITES Appendix II(2017年起全部黄檀属)。需出口许可证+美国Lacey Act申报种属来源国。欧盟EUTR尽职调查。"),
        ("dalbergia", "黄檀属", "严重", "CITES Appendix II。全球黄檀属(红木/花梨木/酸枝)均受管制。需出口许可+来源证明。"),
        ("sandalwood", "檀香木", "注意", "CITES Appendix II(部分物种)。印度严格管制。需出口许可。"),
        ("agarwood", "沉香", "注意", "CITES Appendix II。需出口许可+来源证明+森林可持续证明。"),
        ("eaglewood", "沉香", "注意", "同上。沉香木。"),
        ("crocodile", "鳄鱼皮", "注意", "CITES Appendix II(多数物种)/I(部分)。需CITES标签+出口许可。美国/欧盟需物种证明。"),
        ("alligator", "短吻鳄皮", "注意", "CITES Appendix II。需标签+出口许可。"),
        ("snake skin", "蛇皮", "注意", "蟒蛇(Python spp.)CITES Appendix II。需标签+合法来源证明。"),
        ("python", "蟒蛇皮", "注意", "同上。蟒蛇皮制品需CITES出口许可。"),
        ("lizard", "蜥蜴皮", "注意", "巨蜥(Varanus spp.)CITES Appendix II。需标签和出口许可。"),
        ("stingray", "鳐鱼皮", "注意", "部分物种受CITES管制。需核查具体物种。"),
        ("turtle shell", "龟壳", "严重", "所有海龟科CITES Appendix I。玳瑁除外。任何海龟制品禁贸。"),
        ("seahorse", "海马", "注意", "CITES Appendix II。需出口许可。中药材常用，需证明合法来源。"),
        ("caviar", "鱼子酱", "注意", "鲟鱼(Acipenseriformes)CITES Appendix II。需CITES标签+配额。"),
        ("sturgeon", "鲟鱼", "注意", "同上。鲟鱼制品(含鱼子酱)受CITES管制。"),
        ("bear bile", "熊胆", "严重", "CITES Appendix I/II。多数国家禁止进口。CITES贸易禁令。"),
        ("musk deer", "麝香", "严重", "CITES Appendix I/II。天然麝香国际贸易严格限制。需核查具体来源。"),
        ("pangolin", "穿山甲", "严重", "CITES Appendix I。全球禁贸。鳞片及制品均禁止。"),
        ("shark fin", "鱼翅", "注意", "部分鲨鱼物种CITES Appendix II(2023新增)。美国/加拿大禁止鱼翅贸易。欧盟需证明合法来源。"),
    ],
    # ═══════════════════════════════════════
    # 木材法规 — 各国具体条例
    # ═══════════════════════════════════════
    "木材法规": [
        ("wood product", "木制品", "注意", "美国Lacey Act(16 USC 3371):需申报木材种属(学名)+采伐国+数量。违法:没收+罚款$10,000-$250,000+监禁。欧盟EUTR(Regulation 995/2010):需尽职调查声明。澳:2012非法采伐禁止法。加拿大:WAPPRITA。"),
        ("timber", "木材", "注意", "同上。跨境木材贸易需证明合法采伐(FLEGT许可或CITES许可视物种)。"),
        ("plywood", "胶合板", "注意", "美国TSCA Title VI:甲醛排放<0.05ppm。CARB Phase 2。欧盟CE+E1级甲醛。澳AS/NZS 2269。"),
        ("mdf", "中密度纤维板", "注意", "同上。甲醛排放标准适用。"),
        ("particle board", "刨花板", "注意", "同上。甲醛排放+木材来源合规。"),
        ("bamboo", "竹子", "一般", "通常不受CITES/Lacey限制。但若化学处理需注意欧盟REACH。竹地板需符合对应建材标准。"),
        ("cork", "软木", "一般", "低风险。需遵守各国植物检疫(ISPM 15)。"),
        ("rattan", "藤条", "注意", "部分藤条物种可能受CITES管制。需核查具体物种。印尼/越南有出口限制。"),
        ("teak", "柚木", "注意", "缅甸柚木受制裁(EU 194/2008)。需FLEGT许可。印度柚木需合法采伐证明。"),
        ("mahogany", "桃花心木", "严重", "CITES Appendix II(大叶桃花心木)。需出口许可+Lacey申报+FLEGT(如适用)。"),
        ("ebony", "乌木/黑檀", "注意", "部分物种CITES Appendix II。需核查种属+出口许可。"),
        ("cedar", "雪松/杉木", "一般", "多数物种不受限。需木材合法来源证明。"),
        ("oak", "橡木", "一般", "低风险。欧美自产通常合规。但需注意法国橡木出口需合法采伐文件。"),
        ("walnut", "胡桃木/核桃木", "一般", "低风险。需合法采伐证明。"),
        ("pine", "松木", "一般", "低风险。需ISPM 15热处理(国际运输包装)。"),
    ],
    # ═══════════════════════════════════════
    # 皮毛/动物制品
    # ═══════════════════════════════════════
    "皮毛动物制品": [
        ("fur", "皮毛", "注意", "美国:部分城市禁售新皮草(洛杉矶/旧金山/纽约市)。联邦:Truth in Fur Labeling Act需标签物种+产地。欧盟:Regulation 1007/2011标签物种+来源+动物福利。"),
        ("dog fur", "狗皮", "严重", "美国Dog and Cat Fur Protection Act禁贸。欧盟Reg 1523/2007禁贸。英/澳/加均禁止进口。"),
        ("cat fur", "猫皮", "严重", "同上。全球主要市场全面禁贸。"),
        ("seal skin", "海豹皮", "严重", "欧盟Reg 1007/2009禁贸(因纽特人例外)。美国Marine Mammal Protection Act禁贸。"),
        ("mink", "貂皮/水貂皮", "注意", "欧盟需动物福利合规。荷兰/奥地利/比利时等国已禁养。美国需标签合规。"),
        ("fox fur", "狐狸皮", "注意", "欧盟需标签+动物福利。部分国家(英国)考虑禁止毛皮养殖。加利福尼亚州禁售。"),
        ("rabbit fur", "兔毛", "注意", "欧盟需标签+动物福利合规。安哥拉兔毛(angora)需注意动物权益组织抵制。"),
        ("wool", "羊毛", "一般", "低风险。美国Wool Products Labeling Act。欧盟需成分标签(Reg 1007/2011)。"),
        ("mohair", "马海毛", "一般", "同羊毛。需成分标签。"),
        ("alpaca", "羊驼毛", "一般", "低风险。需成分标签。"),
        ("cashmere", "羊绒", "一般", "需成分标签。高价值品类可能需动物福利声明(尤其欧盟)。"),
        ("angora", "安哥拉兔毛", "注意", "需动物福利证明。部分品牌/市场(欧盟)对兔毛有伦理审查。"),
        ("down feather", "羽绒", "注意", "欧盟需RDS认证(动物福利)。美国需标签合规(种类+含量%)。活拔羽绒(live-plucked)问题受关注。"),
        ("feather", "羽毛", "注意", "野生鸟类羽毛可能受CITES/MBTA保护。需核查物种来源。"),
        ("leather", "皮革", "注意", "美国:需标签合规。欧盟REACH:六价铬限量<3mg/kg(皮肤接触)。CITES物种皮革见濒危类。"),
        ("exotic leather", "特种皮革", "严重", "鳄鱼/蛇/蜥蜴等需CITES标签+出口许可。未标注的特种皮革可能被扣关。"),
        ("sheepskin", "羊皮", "一般", "低风险。需标签+兽医卫生证(若未鞣制)。"),
        ("cowhide", "牛皮", "一般", "低风险。检疫合规+鞣制处理证明。"),
    ],
    # ═══════════════════════════════════════
    # 食品药品 — 各国准入条例
    # ═══════════════════════════════════════
    "食品药品": [
        ("food", "食品", "注意", "美国FDA:设施注册+Prior Notice(提前通知)+标签合规(21 CFR 101)。欧盟:General Food Law(EC 178/2002)+新型食品认证。英国:UKCA+FSA。澳:FSANZ食品标准。新:SFA。马:MOH。"),
        ("tea", "茶叶", "注意", "欧盟:农残限量(EC 396/2005)非常严格(多项MRL<0.01mg/kg)。美国FDA:合规标签+农残。日本:肯定列表制度。"),
        ("green tea", "绿茶", "注意", "同上。日本/欧盟农残标准最为严格。"),
        ("herbal medicine", "中草药", "严重", "美国FDA:需GRAS认证或NDI申报(21 CFR 170)。不可宣称治疗疾病。欧盟:Traditional Herbal Medicinal Product(THMP)注册(需15年以上使用证明)。英国:MHRA THR。澳:TGA注册。加:NPN(NHP)。"),
        ("herb", "草药", "注意", "同上。各国对中草药分类不同:食品补充剂 vs 药品。标签不可宣称疗效。"),
        ("ginseng", "人参", "注意", "美国FDA:可作为膳食补充剂(DSHEA)。欧盟:部分品种为Novel Food需额外审批。美国野山参需CITES Appendix II。"),
        ("mushroom", "菌菇", "注意", "欧盟:野生菌需铯-137辐射检测(EC 737/90,<600Bq/kg)。干菌菇水分活度+微生物。美国FDA:合规标签。"),
        ("honey", "蜂蜜", "注意", "欧盟:Directive 2001/110/EC(成分标准)+兽药残留限量+健康证书。美国FDA:合规标签(需标注花源)。高果糖浆掺假检测。"),
        ("propolis", "蜂胶", "注意", "欧盟:作为食品补充剂需安全评估。美国FDA:GRAS。" ),
        ("royal jelly", "蜂王浆", "注意", "同上。需冷链运输+保质期证明。"),
        ("spice", "香辛料", "注意", "欧盟:农残+微生物+黄曲霉毒素(EC 1881/2006)。美国FDA:FSMA预防控制。部分香料需辐照声明。"),
        ("chili", "辣椒", "注意", "欧盟:苏丹红禁用。微生物+农残。干辣椒需熏蒸证明。"),
        ("saffron", "藏红花", "注意", "高价值品类。需纯度证明(ISO 3632)。欧盟需原产地+农残检测。"),
        ("dried fruit", "干果", "注意", "欧盟:二氧化硫残留限量+农残。美国FDA:合规标签。需熏蒸/辐照证明。"),
        ("nut", "坚果", "注意", "欧盟:黄曲霉毒素限量(EC 1881/2006: 2-8μg/kg视品种)。美国FDA:过敏原标签(FALCPA)。"),
        ("sesame", "芝麻", "注意", "美国FDA:过敏原标签(FALCPA 2023)。欧盟:过敏原标签(Reg 1169/2011)。"),
        ("rice", "大米", "注意", "欧盟:农残+砷限量(无机砷<0.2mg/kg,EC 2015/1006)。美国FDA:合规标签。日本:农残肯定列表。"),
        ("noodle", "面条", "注意", "欧盟:进口面条需合规标签+添加剂(EC 1333/2008)。美国FDA:合规。含蛋需检疫。"),
        ("sauce", "酱料", "注意", "美国FDA:酸度(pH<4.6可低风险)+标签。欧盟:添加剂合规+过敏原。含肉/海鲜需额外检疫。"),
        ("vinegar", "醋", "一般", "低风险。欧盟:需合规标签。美国FDA:低酸食品简化。"),
        ("candy", "糖果", "注意", "欧盟:添加剂合规+色素(部分偶氮色素受限)+过敏原。美国FDA:色素需FD&C认证。"),
        ("chocolate", "巧克力", "注意", "欧盟:可可含量标准(Directive 2000/36/EC)。美国FDA:可可含量+合规标签。"),
        ("coffee", "咖啡", "一般", "低风险。欧盟:农残+赭曲霉毒素A限量。美国FDA:GRAS。"),
        ("supplement", "膳食补充剂", "严重", "美国FDA:DSHEA合规+GMP+结构功能声明(不可宣称疗效)。欧盟:Food Supplement Directive 2002/46/EC+各国不同上限。加:NPN注册。澳:TGA Listed Medicine。"),
        ("vitamin", "维生素", "注意", "同上。需符合各国上限值。标签需RDA百分比。"),
        ("protein powder", "蛋白粉", "注意", "同上。美国FDA:GRAS或NDI。欧盟:需符合运动营养标准。需微生物+重金属检测。"),
    ],
    # ═══════════════════════════════════════
    # 化妆品/个人护理
    # ═══════════════════════════════════════
    "化妆品个人护理": [
        ("cosmetic", "化妆品", "注意", "美国FDA MoCRA(2023):设施注册+产品列名+不良事件报告。欧盟:CPNP通报(Reg 1223/2009)+安全评估报告(CPSR)+负责人。英国:SCPN通报。澳:NICNAS。加:CNF。"),
        ("skincare", "护肤品", "注意", "同上。当面霜/精华按化妆品监管。不可宣称疗效(否则按药品)。"),
        ("essential oil", "精油", "注意", "欧盟:CLP法规(EC 1272/2008)分类标签+过敏原声明(26种)+IFRA标准。美国FDA:化妆品合规+标签。"),
        ("perfume", "香水", "注意", "欧盟:IFRA+过敏原标签。美国FDA:合规。含酒精需易燃品标签+运输合规(UN1266)。"),
        ("soap", "肥皂", "一般", "美国:如是真皂(碱+油脂)可豁免化妆品注册。抗菌皂含药物成分按OTC药品。欧盟:需CPNP(按化妆品)。"),
        ("shampoo", "洗发水", "注意", "同上化妆品。需CPNP/FDA注册。表面活性剂需符合生物降解标准(欧盟 Detergent Regulation)。"),
        ("hair dye", "染发剂", "严重", "欧盟:严格限制(Reg 1223/2009 Annex III)部分成分禁用。美国FDA:部分煤焦油染料需警告标签。需皮肤敏感性测试数据。"),
        ("sunscreen", "防晒霜", "严重", "美国FDA:作为OTC药品监管(21 CFR 352),需NDA/ANDA或符合OTC专论。欧盟:作为化妆品但SPF/UVA需验证(ISO 24444)。澳:TGA Listed(作为药品)。加:NPN。"),
        ("makeup", "彩妆", "注意", "需CPNP/FDA注册。眼影/口红等眼部唇部产品需微生物安全+重金属检测(铅<10ppm FDA建议)。"),
        ("lipstick", "口红", "注意", "同上。唇部产品需微生物+重金属。色素需合规(FD&C/EU Annex IV)。"),
        ("nail polish", "指甲油", "注意", "欧盟:甲醛/甲苯等限用。美国FDA:合规。易燃品(UN1263)运输合规。"),
        ("toothpaste", "牙膏", "注意", "美国FDA:含氟牙膏按OTC药品。欧盟:按化妆品。氟含量需符合各国标准。"),
        ("deodorant", "止汗露", "注意", "美国FDA:止汗剂(antiperspirant)按OTC药品。除臭剂(deodorant)按化妆品。铝盐含量合规。"),
        ("face mask", "面膜", "注意", "按化妆品监管。片状面膜需微生物检测+防腐剂挑战测试。"),
    ],
    # ═══════════════════════════════════════
    # 电子产品
    # ═══════════════════════════════════════
    "电子产品": [
        ("electronic", "电子产品", "注意", "美国FCC Part 15(EMC)+UL/ETL安全认证。欧盟CE(RED+LVD+EMC)+RoHS+WEEE。英国UKCA。澳RCM。新IMDA。马SIRIM。加ICES+CSA。"),
        ("battery", "电池", "严重", "锂电池UN38.3测试(UN Manual of Tests and Criteria Part III 38.3)+MSDS+IEC 62133。美国DOT+UL 2054/1642。欧盟CE+电池指令(2006/66/EC)+新电池法规(EU 2023/1542,2024起)。空运IATA DGR/海运IMDG Code。"),
        ("lithium battery", "锂电池", "严重", "同上。容量>100Wh需额外审批。独立运输需UN3480(锂离子)/UN3090(锂金属)。设备内置需UN3481/UN3091。UN38.3.4.4强制检测。"),
        ("charger", "充电器", "注意", "美国FCC+UL/ETL+DoE能效。欧盟CE+LVD+EMC+ErP能效(EC 2019/1782)+RoHS。需符合各国电压插头标准(US: Type A/B 120V 60Hz, EU: Type C/F 230V 50Hz, UK: Type G 230V 50Hz, AU: Type I 230V 50Hz)。"),
        ("power bank", "充电宝", "严重", "按锂电池运输要求。UN3480。需UN38.3+IEC 62133。航空运输需≤100Wh(或航空公司批准)。部分国家(印度BIS)需强制认证。"),
        ("led light", "LED灯", "注意", "美国FCC+UL+Energy Star。欧盟CE+LVD+EMC+RoHS+ErP能效(EC 2019/2020)。需IES LM-79/80测试报告。"),
        ("usb cable", "USB数据线", "注意", "欧盟CE+RoHS。美国FCC(若有信号传输)。USB-IF认证(可选但推荐)。"),
        ("bluetooth", "蓝牙设备", "注意", "美国FCC ID(Part 15.247)。欧盟CE(RED)。英国UKCA。澳RCM。加ISED。需蓝牙SIG认证。"),
        ("wifi", "WiFi设备", "注意", "同上。美国FCC。欧盟RED。2.4GHz/5GHz频段合规各国不同。"),
        ("speaker", "音箱", "注意", "美国FCC。欧盟CE(RED或LVD+EMC)。RoHS。无线音箱需额外RED/FCC ID。"),
        ("earphone", "耳机", "注意", "同上。无线耳机需RF合规(SAR/MPE评估)。有线耳机低风险。"),
        ("smart watch", "智能手表", "注意", "美国FCC+UL。欧盟CE(RED+LVD)+RoHS。健康监测功能可能按医疗器械(PPG心率传感器)。含锂电池按UN3481。"),
        ("drone", "无人机", "严重", "美国FAA注册(>250g)+Remote ID。欧盟EASA分类(C0-C4)+CE Class marking。英国CAA。澳CASA。多数国家需操作许可+保险。相机+RF发射需额外认证。"),
        ("toy electronic", "电子玩具", "严重", "儿童产品合规(见儿童产品)+电子安全。美国ASTM F963+CPC。欧盟EN 62115+CE。电池仓需螺丝固定。"),
    ],
    # ═══════════════════════════════════════
    # 儿童产品 — 各国最严格监管
    # ═══════════════════════════════════════
    "儿童产品": [
        ("children product", "儿童产品", "严重", "美国CPSIA(15 USC 2051):需CPC证书+第三方CPSC认可实验室检测+追踪标签(15 USC 2063)。欧盟:CE+EN71系列+REACH+GPSD(2001/95/EC)。澳:AS/NZS ISO 8124。加:CCPSA+SOR/2011。"),
        ("toy", "玩具", "严重", "美国ASTM F963+CPC+第三方检测。欧盟EN71-1(物理)/EN71-2(燃烧)/EN71-3(特定元素迁移19项限值)+CE。澳AS/NZS ISO 8124。马MS 1774。新SS 474。"),
        ("baby product", "婴儿用品", "严重", "美国CPSIA+16 CFR Part 1219/1220(床栏)+1225(手提婴儿座椅)。欧盟EN 14350(饮水设备)+EN 1400(奶嘴)+EN 1888(推车)+REACH。加SOR/2016。"),
        ("plush toy", "毛绒玩具", "注意", "美国ASTM F963+燃烧测试(16 CFR 1610)+CPC。欧盟EN71-1/2/3+CE。填充物需卫生标准(欧盟EN 71-3可迁移元素<限值)。"),
        ("stuffed toy", "填充玩具", "注意", "同上。需注意纽扣/眼睛等小零件的窒息风险(小零件圆筒测试)。"),
        ("wooden toy", "木质玩具", "注意", "同上。需加木材合规(合法采伐)+涂料重金属(Pb<90ppm美国,+涂层中8种可迁移元素欧盟)。"),
        ("doll", "玩偶", "注意", "同上。头发/衣物需燃烧测试。化妆品/香水成分额外限制(邻苯二甲酸酯)。"),
        ("puzzle", "拼图", "注意", "同上。油墨/涂料需无毒。小零件警示(<3岁)。"),
        ("art supply", "美术用品", "注意", "美国LHAMA(ASTM D4236)+毒性评估。欧盟EN71-7(指画颜料)+CE。需无毒认证(AP Seal)。"),
        ("baby clothing", "婴儿服装", "注意", "美国CPSIA+16 CFR 1610(燃烧)+1615/1616(睡衣)。欧盟EN 14878(燃烧)+EN 14682(抽绳安全)+REACH。纽扣/拉链需牢固。"),
        ("crib", "婴儿床", "严重", "美国16 CFR 1219/1220+CPSC强制检测。欧盟EN 716。澳AS/NZS 2172。多数国家有严格强制性标准。"),
        ("stroller", "婴儿车", "严重", "美国16 CFR 1227(ASTM F833)+CPC。欧盟EN 1888+CE。澳AS/NZS 2088。"),
        ("car seat", "儿童安全座椅", "严重", "美国FMVSS 213(NHTSA强制性)+第三方检测。欧盟ECE R44/04或R129(i-Size)。澳AS/NZS 1754。各国均有强制性安全标准。"),
        ("high chair", "儿童高脚椅", "注意", "美国ASTM F404+CPC。欧盟EN 14988+CE。"),
    ],
    # ═══════════════════════════════════════
    # 文化财产/文物
    # ═══════════════════════════════════════
    "文化财产文物": [
        ("antique", "古董", "严重", "美国:100年以上文物需遵守CPIA(19 USC 2601)+ARPAC。特定国家(中国/意大利/埃及等)有双边协议。欧盟:Reg 116/2009出口许可制度。英国:出口许可(100年以上+价值超限)。"),
        ("cultural relic", "文物", "严重", "中国:禁止1911年前文物出口(《文物保护法》第60条)。1949年前文物需文物局出口许可。UNESCO 1970公约:非法进出口文物应返还。"),
        ("artifact", "出土物", "注意", "需来源证明(provenance)。考古遗址物品多数国家禁止出口。UNESCO 1970+UNIDROIT 1995公约。"),
        ("fossil", "化石", "注意", "中国:古脊椎动物化石禁止出口。美国:公有土地采集需BLM许可。私人土地视各州法。欧盟:需来源证明+出口许可(文化财产)。"),
        ("painting", "画作", "注意", "50年以上可能受各国文化财产出口管制。中国:1911年前禁止出口,1949年前需审批。欧盟需出口许可。"),
        ("calligraphy", "书法", "注意", "同上。中国书画作品出口管制。"),
        ("sculpture", "雕塑", "注意", "同上。视年代和材质决定管制级别。"),
        ("ceramic antique", "古陶瓷", "严重", "中国:宋/元/明/清瓷器均受出口管制。需文物局文物出境许可。UNESCO公约保护。"),
        ("coin", "古钱币", "注意", "视年代和来源国。某些古币受文化财产法管制。"),
        ("manuscript", "手稿", "注意", "古籍/手稿可能受文化财产法管制。需来源证明。"),
        ("religious artifact", "宗教文物", "注意", "各国对宗教文物的出口管制严格。需来源证明+可能需宗教机构许可。"),
    ],
    # ═══════════════════════════════════════
    # 纺织品 — 各国标签+安全标准
    # ═══════════════════════════════════════
    "纺织品": [
        ("textile", "纺织品", "注意", "美国:Textile Fiber Products Identification Act(15 USC 70):需纤维成分标签(%含量)+原产地+RN号+洗涤说明(16 CFR 423)。欧盟:EU 1007/2011:纤维成分标签+原产地。加拿大:Textile Labelling Act。澳:Commerce Act。"),
        ("silk", "丝绸", "一般", "低风险。需成分标签+原产地。若含偶氮染料(欧盟REACH Annex XVII)需检测(<30ppm)。阻燃剂需合规。"),
        ("cotton", "棉", "一般", "有机棉需GOTS/OCS认证方可做有机宣称。普通棉成分标签+原产地。"),
        ("organic cotton", "有机棉", "注意", "需GOTS(全球有机纺织品标准)或OCS认证。美国:如需有机宣称需USDA NOP认证。欧盟:需符合有机农业法规(EC 834/2007)。"),
        ("linen", "亚麻", "一般", "低风险。成分标签+原产地。欧洲亚麻可做产地宣称。"),
        ("hemp", "大麻纤维", "注意", "工业大麻(THC<0.3%):多数国家合规。美国2018 Farm Bill合法化。欧盟需THC<0.2%。需证明非毒品大麻。"),
        ("polyester", "涤纶", "一般", "低风险。成分标签。欧盟需符合REACH(化学品安全)。再生涤纶(Recycled)需GRS认证方可做环保宣称。"),
        ("nylon", "尼龙", "一般", "同上。"),
        ("viscose", "黏胶纤维", "注意", "欧盟需符合REACH。部分品牌对黏胶/人造丝的森林来源有可持续性要求(FSC/Canopy)。"),
        ("rayon", "人造丝", "注意", "同上。人造丝/黏胶需注意二硫化碳排放(生产端,非产品端)。"),
        ("elastic", "弹性纤维", "一般", "低风险。成分标签。含氨纶(spandex/elastane)需标注。"),
        ("denim", "牛仔布", "一般", "低风险。成分标签+洗涤说明。做旧工艺可能需甲醛检测。"),
        ("embroidery", "刺绣", "一般", "低风险。含金属线(金银线)可能涉及微量金属检测(<限值)。手工刺绣高价值品可能涉及文化遗产出口。"),
        ("dye", "染料", "注意", "欧盟REACH:偶氮染料禁用(22种芳香胺<30mg/kg)。天然染料低风险。荧光染料/分散染料部分受限。"),
        ("azo dye", "偶氮染料", "严重", "欧盟REACH Annex XVII Entry 43:22种致癌芳香胺限值<30mg/kg。检测标准:EN 14362。不合规产品召回风险极高。"),
    ],
    # ═══════════════════════════════════════
    # 珠宝首饰
    # ═══════════════════════════════════════
    "珠宝首饰": [
        ("jewelry", "首饰", "注意", "美国:需FTC珠宝指南(贵金属标记+宝石处理披露)。儿童首饰需CPSIA+铅限量(<90ppm基材,<100ppm总铅)。欧盟:REACH(铅<0.05%+镍释放<0.5μg/cm²/week)+镉<100ppm。加州Prop 65。"),
        ("gold", "黄金/金", "注意", "美国FTC:需标注K金纯度(10K/14K/18K等)。低于10K不可称gold。欧盟:需纯度标记+化验印记。需关注冲突矿产(刚果金等)。"),
        ("silver", "银", "注意", "同上。Sterling silver≥92.5%纯银。需纯度标记。"),
        ("platinum", "铂金", "注意", "同上。需纯度标记(850/900/950等)。"),
        ("diamond", "钻石", "注意", "需Kimberley Process证书(防止冲突钻石)。美国FTC:合成钻石需标注(lab-grown/synthetic)。欧盟需KP证书。"),
        ("gemstone", "宝石", "注意", "FTC:需披露处理方式(加热/填充/辐照)。合成宝石需标明。部分宝石(翡翠jadeite)可能受缅甸制裁。"),
        ("pearl", "珍珠", "注意", "淡水珍珠低风险。海水珍珠需来源证明。部分珍珠贝母可能受CITES(如大珠母贝)。"),
        ("jade", "翡翠/玉", "注意", "缅甸翡翠(jadeite)受美国缅甸制裁法(JADE Act 2008)限制。需证明非缅甸产或符合制裁例外。俄罗斯部分玉矿受制裁。"),
        ("amber", "琥珀", "注意", "内含生物包裹体的琥珀可能受CITES管制。需核查具体标本。波罗的海琥珀低风险。"),
        ("crystal", "水晶", "一般", "低风险。合成水晶标为人造。天然水晶需标明产地(可选)。"),
        ("bead", "珠子/串珠", "一般", "儿童串珠需铅限量。成人装饰品低风险。"),
        ("metal accessory", "金属饰品", "注意", "欧盟REACH:镍释放限值(EN 1811:<0.5μg/cm²/week,直接长期接触)。铅<0.05%。镉<0.01%。美国:加州Prop 65。"),
    ],
    # ═══════════════════════════════════════
    # 陶瓷/玻璃/家居
    # ═══════════════════════════════════════
    "陶瓷玻璃家居": [
        ("ceramic", "陶瓷", "注意", "食品接触陶瓷:美国FDA 21 CFR 175+加州Prop 65(铅镉溶出)。欧盟:84/500/EEC+1935/2004/EC(铅<4mg/L,镉<0.3mg/L)。装饰陶瓷:低风险。"),
        ("porcelain", "瓷器", "注意", "同上。食品接触瓷器需铅镉溶出检测。餐具+厨具。"),
        ("pottery", "陶器", "注意", "同上。手工陶器需铅镉检测(尤其釉面彩绘陶)。"),
        ("glass", "玻璃制品", "一般", "食品接触玻璃:需重金属迁移检测。铅水晶玻璃:加州Prop 65警告。装饰玻璃低风险。"),
        ("candle", "蜡烛", "注意", "美国ASTM F2417(防火安全)。欧盟GPSD+EN 15493(容器蜡烛)+EN 15494(室外蜡烛)。香薰蜡烛需CLP标签(过敏原)。"),
        ("incense", "香薰/线香", "注意", "欧盟CLP法规+REACH。燃烧产物安全。美国FHSA(毒性)。"),
        ("furniture", "家具", "注意", "美国:甲醛排放(TSCA Title VI/CARB Phase 2)。欧盟:EUTR(木材合法来源)+REACH(化学品)+甲醛排放(E1级)。英国UKFR(阻燃)。澳AS/NZS。儿童家具需额外安全标准。"),
        ("mattress", "床垫", "注意", "美国:16 CFR 1632/1633(阻燃标准)。欧盟:EN 597。英国BS 7177。"),
        ("carpet", "地毯", "注意", "美国:16 CFR 1630/1631(阻燃)。欧盟:CE+EN 14041+REACH。手工地毯可能涉及文化遗产出口(如波斯地毯/西藏地毯)。"),
        ("pillow", "枕头", "注意", "需填充物卫生标准+阻燃合规。羽绒枕需RDS(见羽绒)。"),
        ("kitchenware", "厨具", "注意", "食品接触材料:美国FDA 21 CFR 170-199。欧盟:Reg 1935/2004+具体指令(陶瓷/塑料/不锈钢)。硅胶厨具需符合BfR标准。"),
        ("cutlery", "餐具", "注意", "同上。不锈钢餐具需食品级别(AISI 304/316)。木制餐具需食品接触合规。"),
    ],
    # ═══════════════════════════════════════
    # 包装/运输 — 通用出关要求
    # ═══════════════════════════════════════
    "包装运输通用": [
        ("wood packaging", "木质包装", "严重", "ISPM 15国际标准:木质包装材料需热处理(HT)或溴甲烷熏蒸(MB)+IPPC标记。无标记木质包装可能被各国海关强制退运或销毁。美国/欧盟/澳/加/新/马均强制。"),
        ("pallet", "托盘", "严重", "同上。木质托盘必须ISPM 15合规+IPPC标记。塑料/金属托盘豁免。"),
        ("plastic packaging", "塑料包装", "注意", "欧盟:SUP Directive(一次性塑料指令2019/904)+包装废弃物指令(94/62/EC)+PPWR(2025新规)。美国:部分州(CA/WA/OR)有EPR法规。"),
        ("carton", "纸箱/纸包装", "一般", "低风险。需注意各国环保包装法规。欧盟需符合94/62/EC(重金属限量:铅镉汞六价铬总和<100ppm)。"),
        ("label requirement", "标签要求", "注意", "各国对进口商品标签通用要求:产品名称+原产地(Country of Origin/Made in XXX)+成分/材质+安全警告+语言(目的国官方语言)。美国:Customs 19 CFR 134。欧盟:各国语言要求不同。"),
        ("country of origin", "原产地标记", "注意", "美国:所有进口商品须标原产地(19 USC 1304)。欧盟:非强制但推荐。纺织品/食品有额外原产地要求。错标或漏标可能被海关扣押。"),
        ("customs value", "海关估值", "注意", "WTO Customs Valuation Agreement:按成交价格法(Transaction Value)估值。低报货值属欺诈。美国CBP:可罚款+扣押。欧盟:UCC。澳洲:ABF严格审查。"),
        ("hs code", "HS编码", "注意", "所有进出口商品需正确HS编码(6-10位)。错误编码导致关税差异可能被罚。美国HTSUS/欧盟CN/英国UK Global Tariff/澳Schedule 3。"),
        ("ce marking", "CE标志", "注意", "欧盟强制:需CE标志的产品类别:电子产品/玩具/机械/PPE/医疗器械等。CE须基于合格评定程序(Module A-H)+技术文件+EU DoC。"),
        ("ukca", "UKCA标志", "注意", "英国脱欧后强制(2025起):取代CE。适用产品范围类似CE。过渡期后CE不再被英国接受。"),
        ("fcc", "FCC认证", "注意", "美国强制:射频设备需FCC ID(Part 15/18)。无意辐射体(Part 15 Subpart B)+有意辐射体(Part 15 Subpart C)。"),
        ("fda registration", "FDA注册", "注意", "美国强制:食品设施+医疗器械+化妆品设施+药品设施。须有美国代理人(US Agent)。"),
        ("insurance", "保险/运输险", "注意", "高价值/易碎品建议投保。Incoterms 2020定义责任划分。建议:EXW/FOB/CIF中选CIF(卖方投保)。海关扣留/退运风险需考虑。"),
    ],
}

def check_materials(materials_text, markets=None):
    """检测产品材质在各市场的合规风险"""
    if markets is None:
        markets = ['US', 'UK', 'AU', 'CA', 'SG', 'MY', 'EU']

    ac = ACAutomaton()
    rule_map = {}  # keyword -> (category, severity, info)
    for cat, rules in RULES.items():
        for kw, cn_name, severity, info in rules:
            ac.add_word(kw, cat, severity, info)
            rule_map[kw] = (cat, severity, info)
    ac.build()

    results = ac.search(materials_text)
    # 去重
    seen = set()
    unique = []
    for word, cat, severity, info in results:
        if word not in seen:
            unique.append({'keyword': word, 'category': cat, 'severity': severity, 'info': info})
            seen.add(word)

    return unique

def generate_report(materials_text, markets=None):
    findings = check_materials(materials_text, markets)
    if not findings:
        return {'risk': 'none', 'findings': [], 'summary': '未检测到合规风险。建议确认产品不在上述受限品类范围内。'}

    severe = [f for f in findings if f['severity'] == '严重']
    warning = [f for f in findings if f['severity'] == '注意']
    info = [f for f in findings if f['severity'] == '一般']

    risk = '严重' if severe else ('注意' if warning else '一般')

    return {
        'risk': risk,
        'findings': findings,
        'severe': severe, 'warning': warning, 'info': info,
        'summary': f'检测到 {len(findings)} 项合规风险（严重:{len(severe)} 注意:{len(warning)} 一般:{len(info)}）',
    }
