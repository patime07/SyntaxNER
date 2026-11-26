preprocessing steps:
remove: Diacritics, Tatweel, semi-column attached to words

---

text = الصالحية المفرق - غيث الطراونة - أمر جلالة الملك عبدالله الثاني أمس بتنفيذ حزمة من المشاريع التعليمية والصحية والتنموية وأخرى مرتبطة بالأندية الشبابية و 27 وحدة سكنية في قضاء الصالحية ونايفة في البادية الشرقية خلال ستة اشهر بتمويل من الديوان الملكي الهاشمي .

treeTokens = الصالحيه المفرق - غيث الطراونة - أمر جلالة الملك عبدالله الثاني أمس ب+ تنفيذ حزمة من المشاريع التعليمية و+ الصحية و+ التنموية و+ أخرى مرتبطة ب+ الأندية الشبابية و 27 وحدة سكنية في قضاء الصالحيه و+ نايفه في البادية الشرقية خلال ستة اشهر ب+ تمويل من الديوان الملكي الهاشمي .

1	الصالحيه	صالحيه	PROP+B-LOC	_	ud=PROPN|pos=noun_prop|prc3=0|prc2=0|prc1=0|prc0=Al_det|enc0=0|asp=na|vox=na|mod=na|gen=m|num=s|stt=d|cas=u|per=na|rat=i|token_type=baseword	0	---	_	_

column[0] = sentence id/position
column[1] = form
column[2] = POS

            token = {
                "id": int(columns[0]),      # position in the sentence, starts at 1
                "form": columns[1],         # the token, e.g. "و+"
                "pos": pos_and_tag[0],      # e.g. "PROP"
                "tag": pos_and_tag[1],      # e.g. "B-LOC"
                "head": int(columns[6]),    # id of the parent token (0 = root)
                "relation": columns[7],     # e.g. "MOD", "IDF"
                "feats": columns[5],        # will be used later to find the conjunctions
            }
