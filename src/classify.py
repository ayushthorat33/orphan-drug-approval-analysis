"""Step 2. Label each designation by drug type and disease area.

FDA does not publish either label, so these are keyword rules. They are
imperfect: see validation/ for the hand-check. Rules run top to bottom and the
first match wins.
"""
import re
from pathlib import Path
import pandas as pd

F = Path(__file__).resolve().parents[1] / "data/processed/designations.csv"

DRUG_TYPE = [
    ("Small molecule / other", r"small[- ]molecule"),
    ("RNA / oligonucleotide", r"^(?!.*(vector|\bcar\b)).*(antisense|oligonucleotide|\bsirna|morpholino oligo)"),
    ("Antibody or protein",      # antibodies whose description mentions a target cell
     r"^(?!.*(\bcar\b|chimeric antigen|transduced|vector|t[- ]cells? (genetically|expressing|engineered)|messenger|\bmrna|oligonuc|sirna)).*"
     r"(antibod|\w+mab\b|\bigg\d|growth factor|plasminogen activator|fusion protein)"),
    ("Cell or gene therapy",
     r"gene therapy|\bvector|aav|adeno-?associated|lentivir|retrovir|adenovir|plasmid|crispr|transduced|\bvec\b|\w+(gene|vec)\b [a-z]+vec|parvovec|"
     r"leucel|\bcar[- ]?t\b|chimeric antigen receptor|\bcells?\b(?!.*(antibod|inhibitor|receptor (ant)?agonist))|stromal|cord blood|\bplatelets (produced|derived)|oncolytic|herpes simplex virus|islets|bone marrow|keratinocyte|fibroblasts|chondrocyte|\w+cel\b|(cultured|engineered|allogeneic|autologous|thymus)[\w -]* tissue"),
    ("RNA / oligonucleotide",
     r"oligo|antisense|sirna|small interfering|\bmrna|messenger r|\w+(rsen|siran)\b|phosphorodiamidate|morpholino oligo|micro-?rna|\b(sa|si|sh|m)?rna\b|aptamer|ribonucleic"),
    ("Antibody or protein",
     r"antibod|polypeptide|colony[- ]stimulating|immunoglobulin|globulin|\w+mab\b|\w+cept\b|\w+fusp\b|bispecific|\bigg\d?|\bfab\b|nanobody|fusion protein|recombinant|"
     r"\balfa\b|alfa-|\bbeta-\d|interferon|interleukin|\w+leukin|\w+grastim|\w*poetin|\w+ermin\b|somatropin|somatrogon|insulin|\w+tide alfa|"
     r"antihemophilic|coagulation factor|\bfactor (vii|viii|ix|x|xi|xiii|v)\w*\b|fibrinogen|thrombin|antithrombin|protein c\b|c1[- ](esterase|inhibitor)|albumin|"
     r"asparagin?ase|pegaspargase|\w*glucerase|\w+sidase|\w+sulfatase|\w+lipase\b|\w+plase\b|collagenase|hyaluronidase|\bdornase|deaminase|pegademase|uricase|\w+ticase|pegvaliase|"
     r"\w+kinra\b|\w+tox\b|sulfatase|lysosomal enzyme|\w+paratide\b|parathyroid hormone|toxin|antiven|antisera|immune serum|anti-?thymocyte|vaccine|growth factor|proteinase inhibitor|antitrypsin|surfactant.*protein|hemoglobin|lactoferrin|plasminogen|growth hormone|"
     r"[a-z]{6,}-[a-z]{4}$"),
]

CANCER = (r"cancer|carcinom|leuk[a]?emi|lymphom|myelom|melanom|sarcom|gliom|gliobl|blastom|tumou?r|neoplas|malignan|"
          r"mesotheliom|myelodysplas|myelofibro|macroglobulin|astrocyt|ependym|metasta|polycythemia vera|essential thrombocyth|"
          r"mastocytosis|histiocyt|waldenstr|chordom|thymom|mycosis fungoides|sezary|cutaneous t-cell|oncolog|myeloproliferative|seminoma|insulinoma|craniopharyng|meningioma|\bgist\b|\baml\b|\bcll\b")
AREA = [
    ("Infectious disease", r"tubercul|malaria|\bhiv\b|human immunodeficiency virus|\baids\b|infection|hepatitis [bcd]|leishman|chagas|trypanosom|cytomegalo|aspergill|candid|"
                           r"cryptococc|cryptosporid|pneumocystis|toxoplasm|anthrax|smallpox|ebola|botulis|plague|leprosy|pertussis|rabies|filaria|onchocerc|schistosom|pneumonia|fung|bacteri|sepsis|encephalitis virus|dengue|meningitis"),
    ("Transplant and graft-versus-host", r"graft[- ]*(versus|vs\.?)[- ]*host|gvhd"),
    ("Cancer", CANCER),
    ("Transplant and graft-versus-host", r"(?<!arteriovenous )graft|transplant|engraft"),
    ("Eye", r"crystalline dystrophy|cone[- ]rod|retin(a|al|itis|opath|oschisis)\b|retino|ocular|optic neur|ophthalm|uveitis|kerat(itis|oconj)|corneal|macular|stargardt|leber|usher|choroid|glaucoma|blind|eye"),
    ("Neurology and neuromuscular",
     r"amyotrophic|\bals\b|huntington|parkinson|muscular|myasthen|epilep|seizure|dravet|lennox|spasm|ataxia|neuropath|charcot|rett\b|myoton|dystroph(y|ies|ic) ?(?!epiderm)|multiple sclerosis|"
     r"neuromyel|narcolep|tourette|supranuclear|multiple system atrophy|spinal|stroke|subarachnoid|brain|cerebral|encephalopath|dystonia|dyskines|myoclon|neuralg|fragile x|angelman|"
     r"dementia|palsy|guillain|demyelinat|leukodystroph|alzheimer|creutzfeldt|neurofibrom|hypomyelin|\bnerve|tuberous|migraine|syring|cataplexy|neurodegener|myopath|myosit|spastic|autis|neuronal ceroid|lambert"),
    ("Lung and heart", r"pulmonary|cystic fibrosis|respiratory|bronch|lung|antitrypsin|cardi|heart|ventric|arrhythm|qt|arterial|sarcoid|ductus|kawasaki"),
    ("Blood disorders (non-cancer)",
     r"hemophil|haemophil|sickle|thalass|thrombocytop|anemia|hemoglobinur|von willebrand|factor (vii|viii|ix|x|xi|xiii|v)\w* deficien|neutropen|coagul|thrombo(sis|embol)|bleeding|"
     r"antithrombin|hemochromat|iron overload|hemolytic|cytopenia|hemophagocyt|methemoglob|porphyri|bernard-soulier|glanzmann|hypereosin"),
    ("Metabolic and endocrine",
     r"gaucher|fabry|pompe|mucopolysacch|hunter|hurler|sanfilippo|morquio|niemann|phenylketon|urea cycle|glycogen|lysosom|homocyst|cystinosis|cystinuria|tyrosin|wilson|"
     r"cushing|acromegal|growth hormone|hypoparathy|hyperinsulin|diabet|adrenal|prader|obes|lipodystroph|hypercholesterol|cholesterol|chylomicron|hypophosphat|mitochondr|leigh|"
     r"acid(emia|uria|osis)|(?<!immuno)(?<!cell )(?<!immune )deficiency|metabolic|gangliosid|oxaluria|amyloid|hypogonad|achondroplas|turner|carnitine|hyperammon|x-linked hypo|alkaptonuria"),
]


def first(rules, s, default):
    s = s.lower()
    return next((name for name, rx in rules if re.search(rx, s)), default)


def drug_type(name):
    return first(DRUG_TYPE, name, "Small molecule / other")


def area(designation):
    return first(AREA, designation, "Other")


def main():
    d = pd.read_csv(F, dtype={"id": str})
    d["drug_type"] = d.generic_name.fillna("").map(drug_type)
    d["area"] = d.designation.fillna("").map(area)
    d.to_csv(F, index=False)
    print(d.drug_type.value_counts().to_string(), "\n", d.area.value_counts().to_string())


if __name__ == "__main__":
    main()
