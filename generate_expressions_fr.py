"""Generate the native literary French 'Show, Don't Tell' phrasebook (`expressions_fr.json`)."""

from __future__ import annotations

import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
EXPRESSIONS_FR_PATH = BASE_DIR / "expressions_fr.json"

PRONOUNS_FR = ("Je", "Il", "Elle", "Ils", "Elles")
_TAG_RE = re.compile(r"\[([^\[\]]+)\]")


def _render_forms(template: str) -> dict[str, str]:
    """Expand 3-part [je|il_elle|ils_elles] and 5-part [je|il|elle|ils|elles] tags into exact forms.

    Use '-' inside a bracket option to represent an empty string (e.g. 'figé[-|-|e|s|es]').
    """
    forms: dict[str, str] = {}
    for p_idx, pron in enumerate(PRONOUNS_FR):
        def _pick(match: re.Match) -> str:
            parts = match.group(1).split("|")
            if len(parts) == 3:
                idx = 0 if p_idx == 0 else (1 if p_idx in (1, 2) else 2)
                val = parts[idx]
            elif len(parts) == 5:
                val = parts[p_idx]
            else:
                raise ValueError(f"Invalid bracket tag '{match.group(0)}' in: {template}")
            return "" if val == "-" else val

        rendered = _TAG_RE.sub(_pick, template)
        # Clean accidental double spaces
        rendered = re.sub(r" {2,}", " ", rendered).strip()
        if "[" in rendered or "]" in rendered:
            raise ValueError(f"Unclosed bracket in: {rendered}")
        forms[pron] = rendered
    return forms


def _specs() -> list[tuple[str, str, str, list[str], list[str], list[str]]]:
    """(prefix, category, subcategory, tags, main_pov_templates, other_pov_templates)."""
    return [
        # =====================================================================
        # 1. ÉMOTIONS & MICRO-EXPRESSIONS
        # =====================================================================
        (
            "fr_emo_conf",
            "Émotions & Micro-expressions",
            "Confusion",
            ["confusion", "perplexe", "incompréhension", "doute", "trouble"],
            [
                "[Mon|Son|Leur] regard s'accrocha au détail qui refusait de s'imbriquer.",
                "[Je|Il|Ils] [relus|relut|relurent] la même ligne deux fois, sans parvenir à en saisir le sens.",
                "Rien de ce qui venait d'être dit ne collait avec ce que [je|il|ils] [savais|savait|savaient].",
                "[Mes|Ses|Leurs] pensées se figèrent à mi-chemin d'une réponse.",
                "[Je|Il|Ils] [clignai|cligna|clignèrent] des yeux, persuadé[-|-|e|s|es] d'avoir manqué un maillon de l'échange.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [plissa|plissa|plissèrent] imperceptiblement le front, comme pour compter des pas invisibles.",
                "[Ses|Ses|Leurs] lèvres s'entrouvrirent sur une question qui ne sortit jamais.",
                "[Son|Son|Leur] regard fit la navette entre eux, cherchant à rattraper la conversation.",
                "[Il|Il|Elle|Ils|Elles] [pencha|pencha|penchèrent] la tête de côté, les yeux perdus sur le parquet.",
                "Une lueur d'incompréhension traversa [son|son|leur] visage avant qu'[il|il|elle|ils|elles] ne le lisse.",
            ],
        ),
        (
            "fr_emo_real",
            "Émotions & Micro-expressions",
            "Confusion → Compréhension",
            ["réalisation", "compréhension", "déclic", "révélation", "lucide"],
            [
                "Soudain, le détail épars trouva sa place et tout le tableau s'éclaira d'un coup.",
                "[Mon|Son|Leur] souffle se coupa lorsque l'évidence remonta d'elle-même à la surface.",
                "Le brouillard se déchira d'un seul trait glacé.",
                "Ce qui semblait absurde une seconde plus tôt sonna tout à coup terriblement juste.",
                "[Je|Il|Ils] [cessai|cessa|cessèrent] de bouger : la réponse se tenait sous [mes|ses|leurs] yeux depuis le début.",
            ],
            [
                "[Ses|Ses|Leurs] yeux s'agrandirent d'un cran ; la brume quitta [son|son|leur] visage d'un bloc.",
                "La vérité [le|le|la|les|les] frappa de plein fouet et [sa|sa|leur] nuque se raidit.",
                "[Son|Son|Leur] regard revint brusquement sur la table au moment où le déclic se fit.",
                "Un long soupir [lui|lui|leur] échappa, la confusion cédant la place à une certitude sombre.",
                "[Il|Il|Elle|Ils|Elles] [demeura|demeura|demeurèrent] immobile[-|-|-|s|s], l'évidence venant de tomber entre eux.",
            ],
        ),
        (
            "fr_emo_cold_anger",
            "Émotions & Micro-expressions",
            "Colère contenue",
            ["colère", "colère froide", "colère contenue", "rage froide", "maîtrise"],
            [
                "Une chaleur sourde monta sous [mes|ses|leurs] côtes, mais [je|il|ils] [gardai|garda|gardèrent] une voix parfaitement égale.",
                "[Je|Il|Ils] [plaquai|plaqua|plaquèrent] [mes|ses|leurs] paumes sur [mes|ses|leurs] genoux pour empêcher [mes|ses|leurs] doigts de se crisper.",
                "[Ma|Sa|Leur] mâchoire se verrouilla si fort que [mes|ses|leurs] molaires en devinrent douloureuses.",
                "[Je|Il|Ils] [inspirai|inspira|inspirèrent] lentement par le nez, un goût de fer et de retenue sur la langue.",
                "[Je|Il|Ils] [laissai|laissa|laissèrent] le silence s'étirer jusqu'à ce que le pouls dans [ma|sa|leur] gorge s'apaise.",
            ],
            [
                "[Sa|Sa|Leur] mâchoire se figea comme de la pierre ; un muscle tressauta une fois sous [sa|sa|leur] joue.",
                "[Il|Il|Elle|Ils|Elles] [croisa|croisa|croisèrent] sagement les mains sur la table, les jointures exsangues.",
                "[Sa|Sa|Leur] voix descendit d'un demi-ton, vidée de toute chaleur.",
                "[Ses|Ses|Leurs] narines frémirent à peine — seule fissure dans un masque immobile.",
                "Un trait mince remplaça [sa|sa|leur] bouche ; pas un mot ne dépassa le murmure.",
            ],
        ),
        (
            "fr_emo_burst_anger",
            "Émotions & Micro-expressions",
            "Explosion de colère",
            ["colère", "explosion", "rage", "fureur", "emportement"],
            [
                "Le dernier fil de retenue céda et un torrent brûlant [m'|l'|leur ]envahit la poitrine.",
                "[Ma|Sa|Leur] chaise racla violemment le sol avant même que [je|il|ils] [compris|comprit|comprirent] être debout.",
                "[Je|Il|Ils] [abattis|abattit|abattirent] le plat de la main sur le bois, couvrant ses excuses.",
                "Les mots jaillirent de [ma|sa|leur] gorge assez tranchants pour entailler la chair.",
                "[Mon|Son|Leur] champ de vision se réduisit à un tunnel rouge ; [mes|ses|leurs] mains tremblaient de frapper.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [balaya|balaya|balayèrent] le verre d'un revers de main ; il éclata contre le mur.",
                "Le sang [lui|lui|leur] monta d'un coup jusqu'aux oreilles tandis qu'[il|il|elle|ils|elles] [pivota|pivota|pivotèrent].",
                "[Son|Son|Leur] poing frappa la table assez fort pour faire tinter les assiettes.",
                "[Il|Il|Elle|Ils|Elles] [lâcha|lâcha|lâchèrent] un rire sec, dénué de joie, et [repoussa|repoussa|repoussèrent] le tabouret.",
                "Toute façade de calme vola en éclats ; [ses|ses|leurs] yeux flambaient sombres et grands ouverts.",
            ],
        ),
        (
            "fr_emo_fear",
            "Émotions & Micro-expressions",
            "Peur & Effroi",
            ["peur", "effroi", "terreur", "panique", "angoisse"],
            [
                "Un froid coupant s'infiltra jusqu'à [mes|ses|leurs] os, clouant [mes|ses|leurs] talons au plancher.",
                "[Mon|Son|Leur] estomac se déroba comme si les lattes venaient de s'ouvrir sous [moi|lui|eux].",
                "L'air refusa d'atteindre le fond de [mes|ses|leurs] poumons.",
                "[Mon|Son|Leur] cœur cogna contre [ma|sa|leur] clavicule tel un oiseau pris au piège.",
                "De fins poils se dressèrent sur [mes|ses|leurs] avant-bras avant que [mon|son|leur] esprit ne nomme le danger.",
            ],
            [
                "Le sang quitta [son|son|leur] visage jusqu'à laisser [ses|ses|leurs] lèvres cendrées.",
                "[Il|Il|Elle|Ils|Elles] [recula|recula|reculèrent] d'un demi-pas, le talon heurtant le bord du tapis.",
                "[Ses|Ses|Leurs] pupilles se dilatèrent d'un coup, engloutissant le cercle clair de l'iris.",
                "Un tremblement parcourut [ses|ses|leurs] doigts lorsqu'[il|il|elle|ils|elles] [effleura|effleura|effleurèrent] le loquet.",
                "[Il|Il|Elle|Ils|Elles] [se plaqua|se plaqua|se plaquèrent] contre le plâtre, les yeux rivés sur le seuil.",
            ],
        ),
        (
            "fr_emo_relief",
            "Émotions & Micro-expressions",
            "Soulagement",
            ["soulagement", "apaisement", "détente", "répit"],
            [
                "L'étau qui serrait [mes|ses|leurs] côtes se desserra enfin et [je|il|ils] [m'affaissai|s'affaissa|s'affaissèrent] contre le chambranle.",
                "[Je|Il|Ils] [expirai|expira|expirèrent] un souffle retenu depuis de longues minutes.",
                "Une tiédeur lente revint irriguer le bout engourdi de [mes|ses|leurs] doigts.",
                "[Mes|Ses|Leurs] épaules retombèrent d'un pouce, alourdies par une fatigue soudaine.",
                "[Je|Il|Ils] [fermai|ferma|fermèrent] les paupières un battement, laissant le calme [me|le|les] traverser.",
            ],
            [
                "[Ses|Ses|Leurs] épaules se dénouèrent et retombèrent en une seule expiration lente.",
                "[Il|Il|Elle|Ils|Elles] [appuya|appuya|appuyèrent] le talon de la paume sur [son|son|leur] front en relâchant un souffle tremblant.",
                "La ligne raide de [son|son|leur] dos s'assouplit contre le dossier.",
                "[Ses|Ses|Leurs] phalanges blanches lâchèrent la rampe, doigt après doigt.",
                "Un mince sourire las effaça la crispation autour de [sa|sa|leur] bouche.",
            ],
        ),
        (
            "fr_emo_shame",
            "Émotions & Micro-expressions",
            "Honte & Culpabilité",
            ["honte", "culpabilité", "remords", "embarras", "regret"],
            [
                "Une brûlure sourde grimpa le long de [ma|sa|leur] nuque et picota à la racine des cheveux.",
                "[Je|Il|Ils] [rivai|riva|rivèrent] les yeux sur une rayure du plancher, incapable[-|-|-|s|s] de lever la tête.",
                "Les excuses prirent un goût amer sur [ma|sa|leur] langue avant même de prendre forme.",
                "Un poids lourd descendit au creux de [mon|son|leur] ventre, courbant [ma|sa|leur] posture.",
                "[Je|Il|Ils] [rentrai|rentra|rentrèrent] les mains dans [mes|ses|leurs] manches, soudain conscient[-|-|e|s|es] de chaque regard dans la pièce.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [fixa|fixa|fixèrent] obstinément le revers de [sa|sa|leur] manche, tirant sur un fil lâche.",
                "Des plaques rouges montèrent le long de [ses|ses|leurs] pommettes tandis qu'[il|il|elle|ils|elles] se détournait.",
                "[Il|Il|Elle|Ils|Elles] [racla|racla|raclèrent] deux fois la gorge, le regard glissant vers la fenêtre.",
                "[Ses|Ses|Leurs] épaules se rentrèrent vers l'intérieur, comme pour encaisser un coup.",
                "[Ses|Ses|Leurs] doigts firent tourner l'anneau sur [son|son|leur] pouce jusqu'à blanchir la peau.",
            ],
        ),
        (
            "fr_emo_joy",
            "Émotions & Micro-expressions",
            "Joie retenue",
            ["joie", "bonheur", "joie retenue", "sourire caché", "plaisir"],
            [
                "[Je|Il|Ils] [me mordis|se mordit|se mordirent] l'intérieur de la joue pour retenir un sourire prêt à éclore.",
                "Une légèreté soudaine souleva [ma|sa|leur] poitrine, vive et inattendue.",
                "[Je|Il|Ils] [baissai|baissa|baissèrent] les yeux vers [ma|sa|leur] tasse afin que personne ne surprenne la courbe de [mes|ses|leurs] lèvres.",
                "Une chaleur douce rayonna sous [mon|son|leur] sternum malgré le visage neutre que [je|il|ils] [composais|composait|composaient].",
                "[J'expirai|Il expira|Elle expira|Ils expirèrent|Elles expirèrent] par le nez — presque un rire, rattrapé à temps.",
            ],
            [
                "Le coin de [sa|sa|leur] bouche tressaillit vers le haut avant qu'[il|il|elle|ils|elles] ne l'aplatisse.",
                "Une étincelle franche éclaira [ses|ses|leurs] yeux alors même que [son|son|leur] ton restait sec.",
                "[Il|Il|Elle|Ils|Elles] [détourna|détourna|détournèrent] les yeux vers la vitre pour dissimuler un sourire en coin.",
                "De fines rides se plissèrent au bord de [ses|ses|leurs] paupières, [le|le|la|les|les] trahissant malgré tout.",
                "[Il|Il|Elle|Ils|Elles] [baissa|baissa|baissèrent] la tête pour boire, masquant un amusement silencieux.",
            ],
        ),
        (
            "fr_emo_disgust",
            "Émotions & Micro-expressions",
            "Dégoût",
            ["dégoût", "répulsion", "mépris", "écœurement"],
            [
                "[Mon|Son|Leur] estomac se retourna, âcre et brûlant au fond de [ma|sa|leur] gorge.",
                "[Je|Il|Ils] [eus|eut|eurent] un mouvement de recul d'un demi-pas avant que la politesse ne [me|le|les] retienne.",
                "[J'essuyai|Il essuya|Elle essuya|Ils essuyèrent|Elles essuyèrent] machinalement [ma|sa|leur] paume contre [mon|son|leur] manteau pour effacer le contact.",
                "Un frisson poisseux rampa sur [ma|sa|leur] peau comme de l'huile froide.",
                "[Je|Il|Ils] [retins|retint|retinrent] [mon|son|leur] souffle jusqu'à sortir du sillage de cette odeur.",
            ],
            [
                "[Son|Son|Leur] nez se plissa légèrement, le regard effleurant l'objet comme une pourriture.",
                "[Il|Il|Elle|Ils|Elles] [recula|recula|reculèrent] d'un pouce, la lèvre supérieure relevée avec un haut-le-cœur contenu.",
                "[Il|Il|Elle|Ils|Elles] [posa|posa|posèrent] le verre à bout de bras et [s'essuya|s'essuya|s'essuyèrent] les doigts dans une serviette.",
                "[Ses|Ses|Leurs] yeux devinrent plats et glacés, vidés de la moindre courtoisie.",
                "Un rictus bref tira les commissures de [sa|sa|leur] bouche vers le bas.",
            ],
        ),
        (
            "fr_emo_distrust",
            "Émotions & Micro-expressions",
            "Méfiance",
            ["méfiance", "suspicion", "doute", "garde", "prudence"],
            [
                "[Je|Il|Ils] [gardai|garda|gardèrent] la table entre nous tout en surveillant l'angle de ses mains.",
                "Son explication glissait trop bien ; [ma|sa|leur] colonne vertébrale se raidit.",
                "[Je|Il|Ils] [répondis|répondit|répondirent] par un sourire de façade tout en repérant chaque issue.",
                "Quelque chose dans son intonation sonnait creux, comme du bois peint.",
                "[Je|Il|Ils] [basculai|bascula|basculèrent] [mon|son|leur] poids sur la pointe des pieds, prêt[-|-|e|s|es] à bouger.",
            ],
            [
                "[Ses|Ses|Leurs] yeux se plissèrent d'une fraction, mesurant la distance jusqu'à la porte.",
                "[Il|Il|Elle|Ils|Elles] [se renversa|se renversa|se renversèrent] contre le dossier, observant mes mains plutôt que mon visage.",
                "[Son|Son|Leur] regard s'attarda sur le couloir avant de revenir, indéchiffrable, sur moi.",
                "[Il|Il|Elle|Ils|Elles] [garda|garda|gardèrent] une épaule orientée vers la sortie, sans jamais s'installer tout à fait.",
                "[Il|Il|Elle|Ils|Elles] [écouta|écouta|écoutèrent] dans un silence immobile, pesant chaque syllabe.",
            ],
        ),
        (
            "fr_emo_stoic",
            "Émotions & Micro-expressions",
            "Stoïcisme sous pression",
            ["stoïcisme", "sang-froid", "calme", "pression", "maîtrise"],
            [
                "[Je|Il|Ils] [ralentis|ralentit|ralentirent] volontairement le battement de [mes|ses|leurs] cils et [gardai|garda|gardèrent] une voix étale.",
                "La douleur pulsait le long de [mon|son|leur] avant-bras, pourtant [je|il|ils] ne [bougeai|bougea|bougèrent] pas d'un millimètre.",
                "[Je|Il|Ils] [verrouillai|verrouilla|verrouillèrent] [mes|ses|leurs] genoux, respirant court pour ne pas trahir le tremblement.",
                "[Je|Il|Ils] [soutins|soutint|soutinrent] son regard sans ciller, laissant le silence faire le reste.",
                "[Mon|Son|Leur] visage se réduisit à une surface lisse, n'offrant aucune prise à la pièce.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] ne [cilla|cilla|cillèrent] pas même lorsque la lame s'arrêta à un pouce de [son|son|leur] col.",
                "[Ses|Ses|Leurs] mains restèrent sûres, les phalanges calmes, la cadence inchangée.",
                "[Il|Il|Elle|Ils|Elles] [répondit|répondit|répondirent] du même ton posé que pour parler du temps.",
                "Pas un trait de [son|son|leur] visage ne bougea lorsque le verre éclata près de [sa|sa|leur] botte.",
                "[Il|Il|Elle|Ils|Elles] [encaissa|encaissa|encaissèrent] les hurlements sans déplacer [son|son|leur] appui d'un cheveu.",
            ],
        ),
        (
            "fr_emo_hidden",
            "Émotions & Micro-expressions",
            "Émotion dissimulée",
            ["émotion dissimulée", "masque", "façade", "retenue", "cacher"],
            [
                "[Je|Il|Ils] [composai|composa|composèrent] un air d'ennui poli avant de [me|se|se] tourner vers elle.",
                "[Ma|Sa|Leur] poitrine se serrait ; [je|il|ils] [pris|prit|prirent] [ma|sa|leur] tasse pour offrir un alibi à [mes|ses|leurs] mains.",
                "[J'avalai|Il avala|Elle avala|Ils avalèrent|Elles avalèrent] la morsure des mots et [offris|offrit|offrirent] un bref hochement de tête.",
                "[Je|Il|Ils] [cachai|cacha|cachèrent] le frémissement de [mes|ses|leurs] doigts derrière [mon|son|leur] dos.",
                "[Je|Il|Ils] [laissai|laissa|laissèrent] échapper un rire lisse qui n'atteignit jamais [mes|ses|leurs] côtes.",
            ],
            [
                "[Son|Son|Leur] sourire arriva pile à l'heure, mais [ses|ses|leurs] yeux restèrent froids comme l'hiver.",
                "Une lueur traversa [ses|ses|leurs] traits et disparut derrière un masque vide en un demi-battement.",
                "[Sa|Sa|Leur] voix demeura légère tandis que [son|son|leur] pouce s'enfonçait durement dans [sa|sa|leur] paume.",
                "[Il|Il|Elle|Ils|Elles] [se tourna|se tourna|se tournèrent] vers l'âtre, prétextant tisonner les braises pour cacher [son|son|leur] visage.",
                "Seule l'immobilité brusque de [ses|ses|leurs] doigts trahit ce que les mots venaient de coûter.",
            ],
        ),
        # =====================================================================
        # 2. DIALOGUES & TENSION SOCIALE
        # =====================================================================
        (
            "fr_dial_hesit",
            "Dialogues & Tension sociale",
            "Hésitation",
            ["hésitation", "doute", "bégaiement", "silence", "dialogue"],
            [
                "La phrase mourut contre [mes|ses|leurs] dents avant même de toucher l'air.",
                "[J'ouvris|Il ouvrit|Elle ouvrit|Ils ouvrirent|Elles ouvrirent] la bouche, [croisai|croisa|croisèrent] son regard, puis [me|se|se] [ravisai|ravisa|ravisèrent].",
                "[Je|Il|Ils] [repris|reprit|reprirent] deux fois, chaque version sonnant plus faible que la précédente.",
                "La vérité pesait derrière [ma|sa|leur] langue, trop lourde pour être poussée dehors.",
                "[Je|Il|Ils] [gardai|garda|gardèrent] la main sur le loquet, pesant le prix d'un mot de plus.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [prit|prit|prirent] une inspiration pour parler, puis la [laissa|laissa|laissèrent] fuir sans bruit par le nez.",
                "[Son|Son|Leur] regard fila deux fois vers la porte avant qu'un début de réponse ne sorte.",
                "[Il|Il|Elle|Ils|Elles] [amorça|amorça|amorcèrent] un mot, le [coupa|coupa|coupèrent] net et [fixa|fixa|fixèrent] [ses|ses|leurs] bottes.",
                "[Ses|Ses|Leurs] doigts battirent une mesure muette sur le rebord pendant qu'[il|il|elle|ils|elles] [cherchait|cherchait|cherchaient] des termes plus sûrs.",
                "Un long silence s'étira avant que [sa|sa|leur] voix n'arrive enfin, plus mince qu'avant.",
            ],
        ),
        (
            "fr_dial_lie",
            "Dialogues & Tension sociale",
            "Mensonge détecté",
            ["mensonge", "trahison", "faux", "alibi", "détecter"],
            [
                "Son récit roulait sans accroc, dépourvu des hésitations brouillonnes d'un vrai souvenir.",
                "[Je|Il|Ils] [surpris|surprit|surprirent] le minuscule accroc dans sa respiration juste avant l'alibi.",
                "Les dates ne collaient pas, mais [je|il|ils] [hochai|hocha|hochèrent] la tête d'un air engageant.",
                "Sa voix restait stable, pourtant son talon gauche tapota une fois sous la table.",
                "[Je|Il|Ils] [le|le|les] [regardai|regarda|regardèrent] multiplier les détails inutiles et [enregistrai|enregistra|enregistrèrent] chaque mot.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [sourit|sourit|sourirent] trop vite, offrant des précisions que personne n'avait demandées.",
                "[Ses|Ses|Leurs] yeux restèrent plantés dans les miens sans cligner, surjouant la franchise.",
                "[Il|Il|Elle|Ils|Elles] [effleura|effleura|effleurèrent] l'arrière de [sa|sa|leur] nuque en citant l'heure — un tic qu'[il|il|elle|ils|elles] [ignorait|ignorait|ignoraient].",
                "[Son|Son|Leur] ton se fit vif et enjoué, enjambant proprement la demi-heure manquante.",
                "Une rougeur légère effleura le haut de [son|son|leur] col lorsqu'[il|il|elle|ils|elles] [répéta|répéta|répétèrent] le nom.",
            ],
        ),
        (
            "fr_dial_awkward",
            "Dialogues & Tension sociale",
            "Malaise silencieux",
            ["malaise", "silence", "gêne", "tension", "embarras"],
            [
                "Le silence entre nous s'épaissit au point de rendre le tic-tac de l'horloge assourdissant.",
                "[Je|Il|Ils] [plongeai|plongea|plongèrent] les yeux dans [ma|sa|leur] tasse vide, soudain fasciné[-|-|e|s|es] par le bord en faïence.",
                "Personne ne tendit la main vers la phrase suivante ; l'air semblait raclé jusqu'à l'os.",
                "[Je|Il|Ils] [décalai|décala|décalèrent] [ma|sa|leur] chaise d'un pouce et le grincement claqua comme un coup de feu.",
                "[Je|Il|Ils] [me raclai|se racla|se raclèrent] la gorge uniquement pour prouver que la pièce contenait encore de l'oxygène.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [s'affaira|s'affaira|s'affairèrent] à réaligner les couverts pour éviter tous les regards.",
                "Nul ne souffla mot ; [il|il|elle|ils|elles] [laissa|laissa|laissèrent] [son|son|leur] regard dériver vers la pluie sur les carreaux.",
                "[Il|Il|Elle|Ils|Elles] [toussota|toussota|toussotèrent] doucement dans [son|son|leur] poing pour meubler un vide que personne ne réclamait.",
                "[Son|Son|Leur] sourire s'effaça par degrés à mesure que la remarque restait sans écho.",
                "[Il|Il|Elle|Ils|Elles] [rajusta|rajusta|rajustèrent] deux fois [ses|ses|leurs] manchettes, attendant qu'un autre brise la glace.",
            ],
        ),
        (
            "fr_dial_calm_threat",
            "Dialogues & Tension sociale",
            "Dialogue calme et menaçant",
            ["menace", "dialogue calme", "intimidation", "froid", "pouvoir"],
            [
                "[Je|Il|Ils] [baissai|baissa|baissèrent] la voix juste assez pour le forcer à se pencher et entendre la menace.",
                "[Je|Il|Ils] [parlai|parla|parlèrent] sans hâte, posant la conséquence sur la table comme on dépose une clé.",
                "[Je|Il|Ils] [souris|sourit|sourirent] doucement et [regardai|regarda|regardèrent] la certitude quitter son visage.",
                "[Je|Il|Ils] [attendis|attendit|attendirent] qu'il relève les yeux pour achever la phrase dans un souffle.",
                "[Je|Il|Ils] [croisai|croisa|croisèrent] les mains et [lui|lui|leur] [offris|offrit|offrirent] l'ultimatum comme s'il s'agissait d'une faveur.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [parla|parla|parlèrent] d'un murmure doux et courant qui glaça toute la tablée.",
                "[Il|Il|Elle|Ils|Elles] ne [haussa|haussa|haussèrent] pas le ton ; [il|il|elle|ils|elles] [posa|posa|posèrent] simplement [sa|sa|leur] tasse avec un soin minutieux.",
                "Un mince sourire effleura [ses|ses|leurs] lèvres tandis qu'[il|il|elle|ils|elles] rappelait l'adresse exacte de ma famille.",
                "[Sa|Sa|Leur] voix ne dépassa jamais le bourdonnement, mais personne n'osa couper.",
                "[Il|Il|Elle|Ils|Elles] [m'observa|m'observa|m'observèrent] dans un silence paisible avant de lâcher deux mots tranquilles.",
            ],
        ),
        (
            "fr_dial_aggr",
            "Dialogues & Tension sociale",
            "Dialogue agressif",
            ["agressif", "dispute", "confrontation", "cri", "hostilité"],
            [
                "[Je|Il|Ils] [entrai|entra|entrèrent] dans sa garde et [crachai|cracha|crachèrent] la question avant qu'il ne puisse se détourner.",
                "[Je|Il|Ils] [tranchai|trancha|tranchèrent] dans son excuse d'une voix assez dure pour faire vibrer les vitres.",
                "[Je|Il|Ils] [me penchai|se pencha|se penchèrent] par-dessus le bureau jusqu'à ce que quelques pouces seulement nous séparent.",
                "[Je|Il|Ils] [jetai|jeta|jetèrent] le registre entre nous et [attendis|attendit|attendirent] qu'il ose nier.",
                "Chaque mot quitta [mes|ses|leurs] lèvres sec et tranchant comme de l'ardoise brisée.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [lâcha|lâcha|lâchèrent] les mots entre [ses|ses|leurs] dents serrées, penché[-|-|e|s|es] par-dessus le comptoir.",
                "[Il|Il|Elle|Ils|Elles] [pointa|pointa|pointèrent] la porte d'un doigt sec, la voix râpeuse comme du fer sur la pierre.",
                "[Son|Son|Leur] ton s'aiguisa comme une lame, coupant court aux formules de politesse.",
                "[Il|Il|Elle|Ils|Elles] [aboya|aboya|aboyèrent] un défi par-dessus le vacarme, mettant quiconque au défi de répondre.",
                "[Il|Il|Elle|Ils|Elles] [claqua|claqua|claquèrent] le dossier et [siffla|siffla|sifflèrent] l'ultimatum assez bas pour mordre.",
            ],
        ),
        (
            "fr_dial_interr",
            "Dialogues & Tension sociale",
            "Interruption",
            ["interruption", "couper la parole", "brusque", "soudain"],
            [
                "[Je|Il|Ils] ne [lui|lui|leur] [laissai|laissa|laissèrent] pas finir le nom — [je|il|ils] [coupai|coupa|coupèrent] droit sur son souffle.",
                "Avant même que [je|il|ils] ne [forme|forme|forment] le mot suivant, le loquet claqua derrière [moi|lui|eux].",
                "[Je|Il|Ils] [levai|leva|levèrent] une main, tranchant son discours au milieu d'une syllabe.",
                "[Ma|Sa|Leur] réplique tomba avant même que l'écho de sa question ne soit mort.",
                "Un fracas de verre brisé déchira le reste de [ma|sa|leur] phrase en deux.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [me coupa|me coupa|me coupèrent] d'un geste sec du poignet, sans même lever les yeux.",
                "[Il|Il|Elle|Ils|Elles] [parla|parla|parlèrent] par-dessus ma protestation comme si la pièce était vide.",
                "[Il|Il|Elle|Ils|Elles] [leva|leva|levèrent] deux doigts, réduisant le commis au silence en pleine excuse.",
                "Un coup sec frappé au battant cisailla [son|son|leur] avertissement net.",
                "[Il|Il|Elle|Ils|Elles] [claqua|claqua|claquèrent] des doigts une fois et les murmures s'éteignirent à mi-souffle.",
            ],
        ),
        (
            "fr_dial_beats",
            "Dialogues & Tension sociale",
            "Incises & Actions (sans « he said »)",
            ["incise", "action", "dialogue", "dit-il", "verbe de parole"],
            [
                "[Je|Il|Ils] [posai|posa|posèrent] la clé entre nous et la [laissai|laissa|laissèrent] tourner jusqu'à l'arrêt.",
                "[Je|Il|Ils] [gardai|garda|gardèrent] les yeux sur la carte tout en suivant la frontière d'une phalange.",
                "[Je|Il|Ils] [rebouchai|reboucha|rebouchèrent] [mon|son|leur] stylo d'un clic sec avant de répondre.",
                "[Je|Il|Ils] [enfonçai|enfonça|enfoncèrent] les mains dans [mes|ses|leurs] poches et [me tournai|se tourna|se tournèrent] vers l'escalier.",
                "[Je|Il|Ils] [poussai|poussa|poussèrent] l'enveloppe d'un pouce plus près sur le chêne.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [écarta|écarta|écartèrent] [son|son|leur] verre pour dégager l'espace entre eux.",
                "[Il|Il|Elle|Ils|Elles] [tira|tira|tirèrent] sur [sa|sa|leur] manchette sans quitter le seuil des yeux.",
                "[Il|Il|Elle|Ils|Elles] [ôta|ôta|ôtèrent] [ses|ses|leurs] lunettes, les [essuya|essuya|essuyèrent] lentement et les [replia|replia|replièrent].",
                "[Il|Il|Elle|Ils|Elles] [laissa|laissa|laissèrent] l'allumette se consumer presque jusqu'aux doigts avant de l'éteindre.",
                "[Il|Il|Elle|Ils|Elles] [adossa|adossa|adossèrent] une épaule au chambranle, les bras lâchement croisés.",
            ],
        ),
        # =====================================================================
        # 3. ACTION, COMBAT & MAGIE
        # =====================================================================
        (
            "fr_act_dodge",
            "Action, Combat & Magie",
            "Esquive",
            ["esquive", "évitement", "combat", "réflexe", "lame"],
            [
                "[Je|Il|Ils] [plongeai|plongea|plongèrent] sous l'arc d'acier ; le vent siffla au ras de [mon|son|leur] crâne.",
                "[Je|Il|Ils] [pivotai|pivota|pivotèrent] sur le talon, laissant son élan l'emporter au-delà de [mes|ses|leurs] côtes.",
                "[Je|Il|Ils] [me jetai|se jeta|se jetèrent] de côté dans le gravier quand le carreau fit éclater le poteau.",
                "[Mon|Son|Leur] corps esquissa l'esquive avant même que [mes|ses|leurs] yeux aient fini de lire son épaule.",
                "[Je|Il|Ils] [roulai|roula|roulèrent] sous le balayage et [me redressai|se redressa|se redressèrent] déjà à demi pivoté[-|-|e|s|es].",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [effaça|effaça|effacèrent] le buste d'un pouce, le manteau frôlant le fil.",
                "[Il|Il|Elle|Ils|Elles] [jeta|jeta|jetèrent] la tête en arrière tandis que les phalanges effleuraient [son|son|leur] nez.",
                "[Il|Il|Elle|Ils|Elles] [fit|fit|firent] un pas de côté d'une économie glaciale, sans quitter ma lame des yeux.",
                "[Il|Il|Elle|Ils|Elles] [bondit|bondit|bondirent] net par-dessus le banc renversé avant que le coup ne tombe.",
                "[Il|Il|Elle|Ils|Elles] [glissa|glissa|glissèrent] à l'intérieur de la garde, laissant la fente se perdre dans le vide.",
            ],
        ),
        (
            "fr_act_impact",
            "Action, Combat & Magie",
            "Impact d'un coup",
            ["impact", "coup", "choc", "douleur", "combat"],
            [
                "Le choc [me|le|les] plia en deux, chassant jusqu'au dernier souffle de [mes|ses|leurs] côtes.",
                "Une gerbe blanche explosa derrière [mes|ses|leurs] paupières lorsque [mon|son|leur] crâne heurta la pierre.",
                "Un goût de cuivre inonda [ma|sa|leur] bouche ; [mes|ses|leurs] genoux oublièrent comment tenir.",
                "La déflagration remonta sec jusqu'à [ma|sa|leur] clavicule.",
                "Le temps sauta d'un demi-battement ; quand il reprit, [je|il|ils] [mâchais|mâchait|mâchaient] de la poussière.",
            ],
            [
                "[Sa|Sa|Leur] tête partit d'un coup sur le côté, projetant un fil rouge depuis [sa|sa|leur] lèvre.",
                "Le coup le cueillit en plein sternum et le souleva de ses talons.",
                "[Il|Il|Elle|Ils|Elles] [se plia|se plia|se plièrent] en arrière par-dessus la balustrade dans un grognement rauque.",
                "[Son|Son|Leur] arme tinta sur les dalles, échappée de doigts engourdis.",
                "[Il|Il|Elle|Ils|Elles] [chancela|chancela|chancelèrent] de deux pas avant que [son|son|leur] genou gauche ne cède.",
            ],
        ),
        (
            "fr_act_adren",
            "Action, Combat & Magie",
            "Montée d'adrénaline",
            ["adrénaline", "combat", "urgence", "réflexe", "tension"],
            [
                "Les sons s'affinèrent en un sifflement coupant ; chaque geste dans la cour ralentit.",
                "Une vague brûlante déferla dans [mes|ses|leurs] membres, effaçant la douleur de [mes|ses|leurs] côtes.",
                "[Ma|Sa|Leur] poigne se referma sur la garde comme du fer froid.",
                "Tout ce qui dépassait trois pas alentour se fondit dans un bruit gris.",
                "Une lucidité électrique claqua soudain derrière [mes|ses|leurs] yeux.",
            ],
            [
                "[Ses|Ses|Leurs] pupilles s'ouvrirent grand ; [sa|sa|leur] respiration se fit brève et silencieuse.",
                "[Il|Il|Elle|Ils|Elles] [baissa|baissa|baissèrent] le centre de gravité, chaque tendon du cou saillant sous la peau.",
                "La nonchalance quitta [son|son|leur] dos d'un coup ; [il|il|elle|ils|elles] [semblait|semblait|semblaient] prêt[-|-|e|s|es] à jaillir.",
                "[Ses|Ses|Leurs] doigts se crispèrent une fois avant de s'immobiliser au-dessus du pommeau.",
                "[Il|Il|Elle|Ils|Elles] [bougea|bougea|bougèrent] d'un demi-temps plus vite qu'avant, brûlant toute hésitation.",
            ],
        ),
        (
            "fr_act_fatigue",
            "Action, Combat & Magie",
            "Fatigue extrême",
            ["fatigue", "épuisement", "endurance", "bout de force"],
            [
                "Du plomb emplissait [mes|ses|leurs] mollets ; franchir le seuil exigea une décision consciente.",
                "[Mes|Ses|Leurs] poumons brûlaient comme du papier déchiré à chaque goulée d'air.",
                "L'épée pesait deux fois plus lourd que cinq minutes plus tôt.",
                "Des taches noires dansaient au bord de [ma|sa|leur] vue à chaque battement de cils.",
                "Seul l'entêtement empêchait [mes|ses|leurs] genoux de s'effondrer dans la boue.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [appuya|appuya|appuyèrent] les deux paumes sur [ses|ses|leurs] genoux, la poitrine battant comme un soufflet.",
                "La pointe de [sa|sa|leur] lame s'abaissa jusqu'à tirer des étincelles des pavés.",
                "La sueur traçait des sillons pâles dans la suie sur [ses|ses|leurs] tempes.",
                "[Il|Il|Elle|Ils|Elles] [cligna|cligna|clignèrent] lentement des yeux, luttant pour empêcher [ses|ses|leurs] paupières de retomber.",
                "[Il|Il|Elle|Ils|Elles] [s'appuya|s'appuya|s'appuyèrent] de tout [son|son|leur] poids contre le montant, les jambes tremblantes.",
            ],
        ),
        (
            "fr_act_flee",
            "Action, Combat & Magie",
            "Fuite",
            ["fuite", "courir", "évasion", "poursuite", "sprint"],
            [
                "[Je|Il|Ils] [franchis|franchit|franchirent] le muret d'un bond et [filai|fila|filèrent] dans la ruelle sans tourner la tête.",
                "[Mes|Ses|Leurs] bottes claquèrent sur l'ardoise mouillée tandis que [je|il|ils] [avalais|avalait|avalaient] les marches trois par trois.",
                "[Je|Il|Ils] [plongeai|plongea|plongèrent] dans la foule, utilisant les manteaux pour casser sa ligne de mire.",
                "L'air glacé [me|lui|leur] trancha la gorge pendant que [je|il|ils] [sprintais|sprintait|sprintaient] vers le coude de la rue.",
                "[Je|Il|Ils] [rabattis|rabattit|rabattirent] le battant d'un coup de pied et [poussai|poussa|poussèrent] le verrou dans la course.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [pivota|pivota|pivotèrent] sur le talon et [détala|détala|détalèrent] vers l'arche, le manteau battant l'air.",
                "[Il|Il|Elle|Ils|Elles] [avala|avala|avalèrent] le talus en trois longues foulées avant de disparaître dans les roseaux.",
                "[Il|Il|Elle|Ils|Elles] [bouscula|bouscula|bousculèrent] deux porteurs, renversant les caisses pour obstruer le passage.",
                "[Il|Il|Elle|Ils|Elles] [courut|courut|coururent] à perdre haleine, jetant un seul regard par-dessus une épaule rentrée.",
                "[Il|Il|Elle|Ils|Elles] [se glissa|se glissa|se glissèrent] par la trappe de la cave et la [referma|referma|refermèrent] sur le noir.",
            ],
        ),
        (
            "fr_act_magic",
            "Action, Combat & Magie",
            "Concentration & Canalisation d'énergie",
            ["magie", "canalisation", "concentration", "énergie", "sort"],
            [
                "[Je|Il|Ils] [rassemblai|rassembla|rassemblèrent] la chaleur diffuse sous [mes|ses|leurs] côtes pour la concentrer en un point vif.",
                "Une vibration électrique bourdonna sur [mes|ses|leurs] phalanges dès que le motif s'ancra.",
                "[Je|Il|Ils] [fermai|ferma|fermèrent] [mon|son|leur] esprit aux cris, tenant le fil tendu entre pouce et index.",
                "L'air autour de [mes|ses|leurs] paumes s'épaissit, chargé d'une odeur d'ozone et de pluie.",
                "[Je|Il|Ils] [calai|cala|calèrent] [mon|son|leur] souffle et [guidai|guida|guidèrent] lentement le courant le long de [mes|ses|leurs] avant-bras.",
            ],
            [
                "[Ses|Ses|Leurs] yeux se réduisirent à deux fentes ; une lueur pâle filtra entre [ses|ses|leurs] doigts.",
                "La poussière autour de [ses|ses|leurs] bottes se souleva d'un pouce et resta suspendue en frémissant.",
                "[Il|Il|Elle|Ils|Elles] ne [murmura|murmura|murmurèrent] rien, pourtant les flammes des chandelles s'inclinèrent vers [sa|sa|leur] paume.",
                "De fines veines argentées grimpèrent le long de [ses|ses|leurs] poignets tandis que le sceau se resserrait.",
                "Le givre rampa depuis [ses|ses|leurs] talons sur la pierre tandis que [son|son|leur] regard restait fixe.",
            ],
        ),
        (
            "fr_act_backlash",
            "Action, Combat & Magie",
            "Contrecoup physique ou mental",
            ["contrecoup", "magie", "épuisement", "choc", "sort"],
            [
                "La trame claqua contre [mes|ses|leurs] tempes comme un câble rompu.",
                "Un filet tiède et salé coula de [ma|sa|leur] narine lorsque le sort s'effondra.",
                "Un vide creux s'ouvrit derrière [mes|ses|leurs] yeux, balayant toute pensée nette.",
                "[Mes|Ses|Leurs] genoux frappèrent la dalle avant que [je|il|ils] ne [comprenne|comprenne|comprennent] que le canal était à sec.",
                "Le monde bascula de biais lorsque la force empruntée se vida d'un seul coup.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [tituba|tituba|titubèrent] d'un pas en arrière, plaquant une main sous [son|son|leur] nez où perlait du sang.",
                "Un frisson violent secoua [ses|ses|leurs] épaules et la lueur s'éteignit d'un bloc.",
                "[Il|Il|Elle|Ils|Elles] [mit|mit|mirent] un genou à terre et [appuya|appuya|appuyèrent] le front contre la dalle fraîche.",
                "De la cendre grise glissa de [ses|ses|leurs] manchettes roussies.",
                "Des cernes sombres se creusèrent sous [ses|ses|leurs] yeux en l'espace d'une seule inspiration.",
            ],
        ),
        # =====================================================================
        # 4. ATMOSPHÈRE & RYTHME
        # =====================================================================
        (
            "fr_atm_place",
            "Atmosphère & Rythme",
            "Description rapide d'un lieu",
            ["lieu", "décor", "atmosphère", "description", "espace"],
            [
                "[J'entrai|Il entra|Elle entra|Ils entrèrent|Elles entrèrent] dans une pièce étroite qui sentait la laine humide et la cendre froide.",
                "Des poutres basses pesaient au-dessus de [ma|sa|leur] tête, noircies par des décennies de suif.",
                "[Je|Il|Ils] [m'arrêtai|s'arrêta|s'arrêtèrent] au bord d'une cour envahie d'orties et d'ardoises fendues.",
                "Une lumière pâle filtrait par des carreaux hauts, encrassés de sel.",
                "Des volets disjoints battaient mollement contre des murs de pierre qui avaient connu de meilleurs siècles.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [attendait|attendait|attendaient] près d'une grille de fer tordue, à demi dévorée par le lierre.",
                "[Il|Il|Elle|Ils|Elles] [traversa|traversa|traversèrent] une salle assez vaste pour des charrettes, vidée à l'exception de draps gris.",
                "[Il|Il|Elle|Ils|Elles] [se tenait|se tenait|se tenaient] sous des arches de pierre d'où la pluie gouttait régulièrement.",
                "[Il|Il|Elle|Ils|Elles] [se pencha|se pencha|se penchèrent] sur un balcon dominant des toits d'ardoise et la brume du port.",
                "[Il|Il|Elle|Ils|Elles] [marqua|marqua|marquèrent] une pause à la fourche où les pavés cédaient la place à la boue.",
            ],
        ),
        (
            "fr_atm_sound",
            "Atmosphère & Rythme",
            "Bruits soudains",
            ["bruit", "son", "soudain", "alerte", "silence brisé"],
            [
                "Une brindille sèche cassa quelque part derrière [mon|son|leur] épaule gauche.",
                "Le fer grinça contre le fer, tranchant net à travers le brouillard.",
                "[Mon|Son|Leur] cœur bondit lorsqu'un volet lourd claqua trois étages plus haut.",
                "Du gravier crissa sous une botte qui n'avait rien à faire là.",
                "Le plancher gémit juste devant [ma|sa|leur] porte — un poids lent, délibéré.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [se figea|se figea|se figèrent] au fracas d'une vitre qui volait en éclats au bout du couloir.",
                "[Sa|Sa|Leur] tête pivota net au clic sec d'un chien qu'on arme.",
                "[Il|Il|Elle|Ils|Elles] [s'immobilisa|s'immobilisa|s'immobilisèrent] à mi-pas lorsqu'une cloche basse sonna une fois depuis le port.",
                "Un raclement métallique derrière le rideau porta aussitôt [sa|sa|leur] main à la ceinture.",
                "[Il|Il|Elle|Ils|Elles] [se retourna|se retourna|se retournèrent] sec au claquement humide des rames mordant l'eau noire.",
            ],
        ),
        (
            "fr_atm_oppress",
            "Atmosphère & Rythme",
            "Ambiance oppressante",
            ["oppressant", "lourd", "étouffant", "tension", "menace"],
            [
                "Le couloir se rétrécit à chaque pas jusqu'à frôler [mes|ses|leurs] épaules de pierre humide.",
                "Un air vicié stagnait, épais comme de la laine mouillée, saturé d'une odeur de rouille.",
                "[Je|Il|Ils] [me sentais|se sentait|se sentaient] observé[-|-|e|s|es] depuis chaque porte éteinte de la place.",
                "Même la flamme de la lanterne rétrécit jusqu'à n'être plus qu'une perle bleue nerveuse.",
                "Le silence pesait contre [mes|ses|leurs] tympans comme de l'eau à dix pieds de profondeur.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [avançait|avançait|avançaient] sous des voûtes basses qui semblaient boire la lueur des torches.",
                "La fumée s'accrochait au plafond, [lui|lui|leur] piquant les yeux et brouillant la sortie.",
                "Les murs se rapprochaient si fort qu'[il|il|elle|ils|elles] [entendait|entendait|entendaient] le frottement de [son|son|leur] manteau contre la brique.",
                "Aucun oiseau ne chantait dans le verger ; même [ses|ses|leurs] pas sonnaient sourds et faux.",
                "[Il|Il|Elle|Ils|Elles] [traversait|traversait|traversaient] une brume si dense que le réverbère suivant n'était qu'une tache blafarde.",
            ],
        ),
        (
            "fr_atm_trans",
            "Atmosphère & Rythme",
            "Transitions temporelles",
            ["transition", "temps", "rythme", "ellipse", "passage du temps"],
            [
                "Lorsque [j'atteignis|il atteignit|elle atteignit|ils atteignirent|elles atteignirent] la route du fleuve, les cloches s'étaient déjà tues.",
                "Trois heures coulèrent sous une bruine grise avant que la grille ne gémisse enfin.",
                "[J'eus|Il eut|Elle eut|Ils eurent|Elles eurent] à peine le temps de fermer le loquet que le tonnerre faisait vibrer la vitre.",
                "Le crépuscule épaissit en encre pendant que [j'attendais|il attendait|elle attendait|ils attendaient|elles attendaient] sur les marches.",
                "Avant même que [mon|son|leur] pouls ne se pose, le second coup retentit.",
            ],
            [
                "Le temps qu'[il|il|elle|ils|elles] [traverse|traverse|traversent] la place, la foule s'était dissoute dans les ruelles.",
                "Deux jours plus tard, l'encre sur le mandat avait à peine séché.",
                "[Il|Il|Elle|Ils|Elles] [venait|venait|venaient] à peine de poser la lampe que des pas montèrent l'escalier.",
                "La nuit tomba d'un bloc avant qu'[il|il|elle|ils|elles] ne [trouve|trouve|trouvent] la borne nord.",
                "Un battement plus tard, la lanterne s'éteignit.",
            ],
        ),
        (
            "fr_atm_cause",
            "Atmosphère & Rythme",
            "Connecteurs de cause & conséquence",
            ["cause", "conséquence", "connecteur", "rythme", "enchaînement"],
            [
                "Les pavés mouillés trahirent [mon|son|leur] talon, [m'|l'|les ]envoyant heurter le rebord de la fontaine.",
                "[Ma|Sa|Leur] manche se prit dans le crochet de fer, [me|le|les] faisant pivoter d'un demi-tour.",
                "Une tuile instable bascula sous [mon|son|leur] poids, déversant de la poussière dans la cage d'escalier.",
                "[Je|Il|Ils] [coincai|coinça|coincèrent] [ma|sa|leur] botte sous le battant, [nous|leur|leur] gagnant trois secondes pour respirer.",
                "La rafale souffla la bougie, replongeant le cabinet dans l'obscurité.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [envoya|envoya|envoyèrent] la table de biais d'un coup de pied, bloquant l'étroite entrée.",
                "[Sa|Sa|Leur] prise glissa sur la rampe humide, [le|le|la|les|les] laissant pendu[-|-|e|s|es] d'un seul poignet.",
                "[Il|Il|Elle|Ils|Elles] [rabattit|rabattit|rabattirent] le volet d'un coup sec, coupant le signal depuis la colline.",
                "[Son|Son|Leur] volte-face renversa l'encrier, étalant des flaques noires sur la carte.",
                "[Il|Il|Elle|Ils|Elles] [jeta|jeta|jetèrent] l'épaule contre le chêne, faisant éclater le vieux verrou de laiton.",
            ],
        ),
        # =====================================================================
        # 5. PSYCHOLOGIE & PENSÉES INTÉRIEURES
        # =====================================================================
        (
            "fr_psy_decis",
            "Psychologie & Pensées intérieures",
            "Décision & Détermination",
            ["décision", "détermination", "choix", "résolution", "volonté"],
            [
                "[Je|Il|Ils] [cessai|cessa|cessèrent] de peser le pour et le contre et [posai|posa|posèrent] la main sur la poignée.",
                "Quoi qu'il y ait de l'autre côté, [j'avais|il avait|elle avait|ils avaient|elles avaient] fini d'attendre sur le seuil.",
                "[Mes|Ses|Leurs] doutes se turent à l'instant où [ma|sa|leur] botte franchit la porte.",
                "Il ne restait aucun chemin sûr — seulement le plus rapide.",
                "[Je|Il|Ils] [calai|cala|calèrent] [mes|ses|leurs] épaules, [verrouillai|verrouilla|verrouillèrent] [ma|sa|leur] mâchoire et [fis|fit|firent] tenir [mon|son|leur] choix.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [referma|referma|refermèrent] le registre d'un claquement sec, la décision visiblement arrêtée.",
                "[Son|Son|Leur] regard cessa d'errer et se posa droit sur la porte.",
                "[Il|Il|Elle|Ils|Elles] [glissa|glissa|glissèrent] la carte dans [son|son|leur] manteau sans vérifier l'itinéraire une seconde fois.",
                "Une immobilité soudaine carra [ses|ses|leurs] épaules : la discussion était close avant même qu'[il|il|elle|ils|elles] ne parle.",
                "[Il|Il|Elle|Ils|Elles] ne [jeta|jeta|jetèrent] pas un seul regard en arrière tandis que [ses|ses|leurs] talons claquaient dans le couloir.",
            ],
        ),
        (
            "fr_psy_doubt",
            "Psychologie & Pensées intérieures",
            "Doute & Remise en question",
            ["doute", "remise en question", "incertitude", "scrupule", "hésitation"],
            [
                "[Je|Il|Ils] [remontai|remonta|remontèrent] le fil de [mon|son|leur] propre raisonnement, cherchant la couture qui s'effilochait.",
                "La certitude se vida de [ma|sa|leur] poitrine, ne laissant qu'un calcul froid.",
                "Toutes les assurances que [j'avais|il avait|elle avait|ils avaient|elles avaient] apportées semblaient soudain minces comme du papier.",
                "[Je|Il|Ils] [retournai|retourna|retournèrent] ce souvenir en tous sens, craignant d'avoir mal lu toute la nuit.",
                "[Ma|Sa|Leur] main resta suspendue à un pouce de la sonnette, soudain peu convaincue.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [s'arrêta|s'arrêta|s'arrêtèrent] au milieu de la pièce, fronçant les sourcils devant un point vide du tapis.",
                "[Son|Son|Leur] pouce tourmenta la tranche de la pièce tandis que [ses|ses|leurs] yeux perdaient leur mise au point.",
                "[Il|Il|Elle|Ils|Elles] [relut|relut|relurent] le billet une troisième fois, la bouche pincée par un doute silencieux.",
                "Quelque chose dans [sa|sa|leur] posture s'affaissa d'un rien à mesure que l'objection faisait son chemin.",
                "[Son|Son|Leur] regard dériva vers la fenêtre, pesant un angle qu'[il|il|elle|ils|elles] n'avait pas prévu.",
            ],
        ),
        (
            "fr_psy_denial",
            "Psychologie & Pensées intérieures",
            "Déni & Mensonge à soi-même",
            ["déni", "mensonge à soi-même", "illusion", "aveuglement"],
            [
                "[Je|Il|Ils] [me répétai|se répéta|se répétèrent] que la tache sur la manche était de la rouille et [continuai|continua|continuèrent] de marcher.",
                "[Je|Il|Ils] [connaissais|connaissait|connaissaient] parfaitement la réponse ; [je|il|ils] [refusais|refusait|refusaient] simplement de la laisser monter aux lèvres.",
                "L'excuse semblait nette alors même que [mon|son|leur] ventre se nouait contre elle.",
                "[Je|Il|Ils] [m'acharnai|s'acharna|s'acharnèrent] à aligner les feuillets pour ne pas compter les chaises vides.",
                "Tant qu'on ne prononçait pas le nom à voix haute, ce n'était encore qu'une rumeur.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [écarta|écarta|écartèrent] l'avertissement d'un rire bref qui se coupa un demi-battement trop tôt.",
                "[Il|Il|Elle|Ils|Elles] [continua|continua|continuèrent] de verser le thé comme si le cliquetis de la porcelaine ne trahissait rien.",
                "[Il|Il|Elle|Ils|Elles] [répéta|répéta|répétèrent] la version rassurante deux fois, davantage pour [ses|ses|leurs] propres oreilles que pour les miennes.",
                "[Il|Il|Elle|Ils|Elles] [rajusta|rajusta|rajustèrent] [ses|ses|leurs] manchettes et [changea|changea|changèrent] de sujet avant que le silence ne morde.",
                "[Ses|Ses|Leurs] yeux glissèrent par-dessus l'enveloppe déchirée comme si un bureau net pouvait l'effacer.",
            ],
        ),
        (
            "fr_psy_memory",
            "Psychologie & Pensées intérieures",
            "Souvenir & Flashback",
            ["souvenir", "flashback", "mémoire", "passé", "hantise"],
            [
                "L'odeur de cèdre mouillé [m'|l'|les ]arracha à dix hivers en arrière avant même de cligner des yeux.",
                "Deux battements durant, la salle de pierre s'effaça, remplacée par la fumée et les cris.",
                "[J'entendis|Il entendit|Elle entendit|Ils entendirent|Elles entendirent] le loquet claquer et [me souvins|se souvint|se souvinrent] aussitôt du bruit d'une autre porte.",
                "Une vieille phrase remonta entière dans [ma|sa|leur] tête, aussi vive que le jour où elle avait été dite.",
                "[Mes|Ses|Leurs] doigts connaissaient le poids de la garde bien avant que [mon|son|leur] esprit ne raccroche.",
            ],
            [
                "[Ses|Ses|Leurs] yeux se vidèrent un instant, regardant droit à travers le mur vers une autre année.",
                "[Il|Il|Elle|Ils|Elles] [effleura|effleura|effleurèrent] la cicatrice pâle le long de [sa|sa|leur] mâchoire sans paraître remarquer [sa|sa|leur] propre main.",
                "À la mention du port, [ses|ses|leurs] épaules se tendirent comme face à un vent ancien.",
                "Une ombre passa sur [son|son|leur] visage, disparue avant que quiconque à table ne la saisisse.",
                "[Il|Il|Elle|Ils|Elles] [se figea|se figea|se figèrent] l'allumette à mi-chemin de la mèche, capti[f|f|ve|fs|ves] d'un son qu'[il|il|elle|ils|elles] seul[-|-|e|s|es] [entendait|entendait|entendaient].",
            ],
        ),
        (
            "fr_psy_obsess",
            "Psychologie & Pensées intérieures",
            "Obsession & Fixation mentale",
            ["obsession", "fixation", "idée fixe", "hantise", "manie"],
            [
                "Toutes les autres pensées glissaient sur [moi|lui|eux] ; seule cette discordance restait clouée en place.",
                "[Je|Il|Ils] ne [pouvais|pouvait|pouvaient] passer devant le bureau sans vérifier la serrure une quatrième fois.",
                "Le sommeil restait mince parce que [mon|son|leur] esprit rejouait sans fin ces trois minutes manquantes.",
                "[Je|Il|Ils] [rayai|raya|rayèrent] la marge jusqu'à déchirer le papier, traquant un motif que personne d'autre ne voyait.",
                "Même au milieu d'une salle comble, [mes|ses|leurs] yeux revenaient d'instinct vers le tiroir scellé.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] n'avait pas dormi ; des croissants sombres creusaient des yeux toujours rivés au plan mural.",
                "[Il|Il|Elle|Ils|Elles] [faisait|faisait|faisaient] tourner la clé de laiton entre pouce et index, heure après heure.",
                "Chaque conversation ramenait immanquablement le même nom, quel qu'en soit le point de départ.",
                "[Son|Son|Leur] bureau disparaissait sous des brouillons identiques, chaque ligne barrée et recommencée.",
                "[Son|Son|Leur] regard accrochait l'aiguille de l'horloge toutes les quelques secondes, mâchoire serrée sur un calcul muet.",
            ],
        ),
        # =====================================================================
        # 6. REGARDS, OBSERVATION & INTRIGUE
        # =====================================================================
        (
            "fr_obs_watch",
            "Regards, Observation & Intrigue",
            "Observer discrètement",
            ["observer", "discrétion", "espionner", "surveiller", "guetter"],
            [
                "[Je|Il|Ils] [gardai|garda|gardèrent] les yeux sur le bord du journal tout en suivant ses bottes dans la vitrine.",
                "[Je|Il|Ils] [fis|fit|firent] mine de renouer un lacet pour gagner trois secondes et compter les gardes.",
                "[Je|Il|Ils] [observai|observa|observèrent] le reflet dans la vitre sombre au lieu de tourner la tête.",
                "[Je|Il|Ils] [bus|but|burent] lentement un café tiède en notant chaque personne qui touchait la porte arrière.",
                "Par la fente des volets, [je|il|ils] [suivis|suivit|suivirent] la lanterne jusqu'au bout de l'impasse.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] ne se tourna jamais vers notre table, pourtant [ses|ses|leurs] yeux suivaient chaque geste dans le miroir.",
                "[Il|Il|Elle|Ils|Elles] [s'attarda|s'attarda|s'attardèrent] devant l'étal, surveillant l'entrée de la ruelle sous le bord de [son|son|leur] chapeau.",
                "[Il|Il|Elle|Ils|Elles] [garda|garda|gardèrent] le menton baissé sur [son|son|leur] livre tout en comptant qui montait l'escalier.",
                "[Son|Son|Leur] regard balaya la cour une fois, indifférent comme la pluie, sans rien manquer.",
                "[Il|Il|Elle|Ils|Elles] [regardait|regardait|regardaient] droit vers la fontaine tout en tendant l'oreille vers le banc derrière.",
            ],
        ),
        (
            "fr_obs_watched",
            "Regards, Observation & Intrigue",
            "Se sentir observé",
            ["observé", "surveillé", "regard", "paranoïa", "pisté"],
            [
                "La peau picota entre [mes|ses|leurs] omoplates, aiguë comme une pointe d'épingle.",
                "[Je|Il|Ils] [résistai|résista|résistèrent] à l'envie de [me|se|se] retourner, inspectant les vitrines sombres à la place.",
                "[Je|Il|Ils] [ralentis|ralentit|ralentirent] près de l'angle juste pour vérifier quels pas ralentissaient derrière [moi|lui|eux].",
                "La rue déserte semblait soudain peuplée, comme une scène aux lampes baissées.",
                "Quand [je|il|ils] [levai|leva|levèrent] enfin les yeux vers le balcon, le rideau oscillait encore.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [marqua|marqua|marquèrent] une pause sous l'arche, la main effleurant [son|son|leur] col tout en balayant les toits.",
                "[Ses|Ses|Leurs] épaules se raidirent ; [il|il|elle|ils|elles] [pressa|pressa|pressèrent] le pas sans tourner la tête.",
                "[Il|Il|Elle|Ils|Elles] [s'arrêta|s'arrêta|s'arrêtèrent] net pour refaire un lacet qui tenait très bien, jaugeant la ruelle derrière.",
                "[Son|Son|Leur] regard fila vers les fenêtres hautes avant qu'[il|il|elle|ils|elles] ne s'engouffre sous le porche.",
                "[Il|Il|Elle|Ils|Elles] [jeta|jeta|jetèrent] un coup d'œil par-dessus l'épaule — sans nervosité, simplement pour vérifier une ombre.",
            ],
        ),
        (
            "fr_obs_gaze",
            "Regards, Observation & Intrigue",
            "Échange de regards",
            ["regard", "échange de regards", "complicité", "défi", "yeux"],
            [
                "Nos yeux se croisèrent par-dessus la salle bruyante et le même verdict silencieux passa entre nous.",
                "[Je|Il|Ils] [soutins|soutint|soutinrent] son regard sans ciller jusqu'à ce qu'il détourne les yeux le premier.",
                "Un seul coup d'œil vif vers la porte latérale [me|lui|leur] suffit pour comprendre qu'elle avait vu la serrure.",
                "[Je|Il|Ils] [baissai|baissa|baissèrent] les yeux en premier, lui cédant la maigre victoire qu'il réclamait.",
                "[Nous échangeâmes|Ils échangèrent|Elles échangèrent|Ils échangèrent|Elles échangèrent] un seul regard plat qui n'appelait aucune traduction.",
            ],
            [
                "[Ses|Ses|Leurs] yeux se verrouillèrent aux miens à travers la foule, stables comme une ligne de mire.",
                "[Il|Il|Elle|Ils|Elles] [lança|lança|lancèrent] un bref regard vers la sortie pour s'assurer qu'on suivait.",
                "Leurs regards se heurtèrent un demi-battement avant de revenir proprement sur le registre.",
                "Un regard noir passa entre eux, assez coupant pour trancher net les bavardages.",
                "[Il|Il|Elle|Ils|Elles] [laissa|laissa|laissèrent] tomber les yeux sur la table, concédant le point sans un mot.",
            ],
        ),
        (
            "fr_obs_clue",
            "Regards, Observation & Intrigue",
            "Indice & Découverte",
            ["indice", "découverte", "enquête", "preuve", "détail"],
            [
                "La poussière couvrait tout le rebord — sauf un rectangle net de la taille d'un registre.",
                "[J'inclinai|Il inclina|Elle inclina|Ils inclinèrent|Elles inclinèrent] la lampe : de la cire pâle avait coulé sur la charnière de laiton.",
                "[Ma|Sa|Leur] botte heurta quelque chose de froid sous le tapis : un bouton arraché net avec son fil.",
                "La boue sur le seuil était sèche sur les bords et fraîche uniquement au talon.",
                "[Je|Il|Ils] [passai|passa|passèrent] un doigt sur le dos du livre ; la reliure s'ouvrit d'elle-même à la page quarante.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [s'accroupit|s'accroupit|s'accroupirent] près du foyer et [souleva|souleva|soulevèrent] un fragment calciné du bout de sa lame.",
                "[Il|Il|Elle|Ils|Elles] [approcha|approcha|approchèrent] le verre de la lanterne en fronçant les sourcils sur le cercle de poudre au bord.",
                "[Il|Il|Elle|Ils|Elles] [toqua|toqua|toquèrent] deux fois sur le panneau : le bois rendit un son creux.",
                "[Ses|Ses|Leurs] yeux se plissèrent sur le calendrier — une date entourée puis grattée presque à blanc.",
                "[Il|Il|Elle|Ils|Elles] [écarta|écarta|écartèrent] le rideau d'un pouce, révélant des rayures fraîches sur le pêne de fer.",
            ],
        ),
        (
            "fr_obs_stealth",
            "Regards, Observation & Intrigue",
            "Furtivité & Infiltration",
            ["furtivité", "infiltration", "discret", "ombre", "silence"],
            [
                "[Je|Il|Ils] [portai|porta|portèrent] [mon|son|leur] poids sur le bord extérieur des semelles pour épargner les lames de pin.",
                "[Je|Il|Ils] [soulevai|souleva|soulevèrent] d'abord le loquet avant de tourner le bouton, étouffant le cliquetis métallique.",
                "[Je|Il|Ils] [restai|resta|restèrent] plaqué[-|-|e|s|es] dans l'ombre de la cage d'escalier jusqu'au passage du faisceau.",
                "[Je|Il|Ils] [calai|cala|calèrent] chaque pas sur le claquement lourd des conduites d'eau au plafond.",
                "[Je|Il|Ils] [me faufilai|se faufila|se faufilèrent] par le châssis entrouvert sans effleurer le lierre sec.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [glissa|glissa|glissèrent] le long du mur comme de l'encre répandue, faisant moins de bruit que le drap.",
                "[Il|Il|Elle|Ils|Elles] [attendit|attendit|attendirent] le timbre du tramway pour couvrir le déclic sec du cadenas.",
                "[Il|Il|Elle|Ils|Elles] [repoussa|repoussa|repoussèrent] le battant pouce par pouce, retenant le pêne du bout du pouce.",
                "[Il|Il|Elle|Ils|Elles] [fondit|fondit|fondirent] derrière le pilier un battement avant que la torche ne tourne l'angle.",
                "[Il|Il|Elle|Ils|Elles] [traversa|traversa|traversèrent] la bande de gravier sur la pointe des pieds, bas et sans hâte.",
            ],
        ),
        # =====================================================================
        # 7. RELATIONS, ATTACHEMENT & CONFLIT
        # =====================================================================
        (
            "fr_rel_roman",
            "Relations, Attachement & Conflit",
            "Tension romantique & Proximité",
            ["tension romantique", "proximité", "attirance", "désir", "frôlement"],
            [
                "Elle s'approcha assez pour ajuster [mon|son|leur] col, et toute réplique brillante quitta [ma|sa|leur] tête.",
                "Ses doigts frôlèrent [mon|son|leur] poignet en tendant la tasse, s'attardant un demi-battement de trop.",
                "L'encadrement de porte était assez large pour deux, pourtant ni l'un ni l'autre ne s'écarta.",
                "[Je|Il|Ils] [observai|observa|observèrent] le pouls battre légèrement au creux de sa gorge et [oubliai|oublia|oublièrent] ce que [je|il|ils] [voulais|voulait|voulaient] dire.",
                "[Ma|Sa|Leur] main hésita à un pouce de son coude avant que [je|il|ils] ne la [ramène|ramène|ramènent] de force dans [ma|sa|leur] poche.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [se pencha|se pencha|se penchèrent] par-dessus le comptoir, baissant la voix jusqu'à n'être entendu[-|-|e|s|es] que d'elle.",
                "[Son|Son|Leur] regard descendit un instant sur [sa|sa|leur] bouche avant de remonter croiser ses yeux.",
                "[Il|Il|Elle|Ils|Elles] ne [recula|recula|reculèrent] pas lorsqu'elle réduisit la distance entre eux — [se contentant|se contentant|se contentant] de rester plus immobile[-|-|-|s|s].",
                "[Son|Son|Leur] pouce effleura le dos de ses phalanges en prenant la clé, lent et délibéré.",
                "Le sourire facile quitta [son|son|leur] visage lorsqu'elle s'approcha, remplacé par quelque chose de plus grave.",
            ],
        ),
        (
            "fr_rel_trust",
            "Relations, Attachement & Conflit",
            "Complicité & Confiance",
            ["complicité", "confiance", "alliance", "loyauté", "soutien"],
            [
                "[Je|Il|Ils] n'[eus|eut|eurent] pas à finir la phrase : elle attrapait déjà son manteau.",
                "Il [me|lui|leur] lança la clé de secours sans même lever les yeux, sûr qu'on la rattraperait au vol.",
                "[Je|Il|Ils] [tendis|tendit|tendirent] le carnet sans en arracher une seule page.",
                "Elle glissa la dernière tasse chaude vers [moi|lui|eux] avant de prendre la sienne.",
                "Aucun serment ne fut nécessaire : quand [je|il|ils] [sortis|sortit|sortirent] sous la pluie, ses bottes s'accordèrent aux [miennes|siennes|leurs].",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [se tint|se tint|se tinrent] épaule contre épaule à la rambarde, ne disant rien et n'ayant besoin de rien.",
                "[Il|Il|Elle|Ils|Elles] ne [compta|compta|comptèrent] pas les pièces rendues ; [il|il|elle|ils|elles] les [glissa|glissa|glissèrent] simplement dans [sa|sa|leur] bourse.",
                "Un sourire bref et facile effleura [sa|sa|leur] bouche dès qu'elle entra dans le hall.",
                "[Il|Il|Elle|Ils|Elles] [tourna|tourna|tournèrent] le dos à la salle sans hésiter, lui confiant la surveillance de la porte.",
                "[Il|Il|Elle|Ils|Elles] [tendit|tendit|tendirent] la lame poignée la première et [attendit|attendit|attendirent] calmement son signe de tête.",
            ],
        ),
        (
            "fr_rel_betray",
            "Relations, Attachement & Conflit",
            "Trahison & Rupture",
            ["trahison", "rupture", "mensonge", "abandon", "choc"],
            [
                "Le sceau de cire était déjà brisé — et une seule personne détenait [mon|son|leur] double de clé.",
                "[Je|Il|Ils] [lus|lut|lurent] la signature au bas du mandat et quelque chose en [moi|lui|eux] refroidit pour de bon.",
                "[Je|Il|Ils] [jetai|jeta|jetèrent] la lettre sur les braises ; rien dans cette enveloppe ne méritait d'être sauvé.",
                "Chaque souvenir du mois écoulé bascula sous [mes|ses|leurs] pieds, soudain sali sur les bords.",
                "[Je|Il|Ils] [dégageai|dégagea|dégagèrent] [ma|sa|leur] main de sa poigne et [reculai|recula|reculèrent] jusqu'à retrouver un air respirable.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [sourit|sourit|sourirent] d'un air désolé tandis que le verrou claquait de [son|son|leur] côté de la grille.",
                "[Il|Il|Elle|Ils|Elles] [posa|posa|posèrent] le registre volé sur le bureau du magistrat sans croiser mon regard.",
                "Toute chaleur déserta d'un coup [sa|sa|leur] voix, ne laissant qu'une distance polie.",
                "[Il|Il|Elle|Ils|Elles] [s'effaça|s'effaça|s'effacèrent] pour laisser passer la patrouille, bras croisés pendant qu'on saisissait mon manteau.",
                "[Son|Son|Leur] expression ne cilla pas une fois lorsqu'[il|il|elle|ils|elles] [nia|nia|nièrent] avoir jamais connu mon nom.",
            ],
        ),
        (
            "fr_rel_grief",
            "Relations, Attachement & Conflit",
            "Deuil & Perte",
            ["deuil", "perte", "chagrin", "tristesse", "absence"],
            [
                "Son manteau pendait toujours derrière la porte de la cuisine, gardant une vague odeur de pluie et de tabac.",
                "[Je|Il|Ils] [dressai|dressa|dressèrent] deux assiettes par habitude, puis [restai|resta|restèrent] à fixer la chaise vide pendant que la soupe refroidissait.",
                "[Ma|Sa|Leur] gorge brûlait trop fort pour pleurer ; seule une douleur sèche et stupide pesait derrière [mes|ses|leurs] yeux.",
                "La maison semblait trop grande, chaque horloge battant dans un espace que personne n'habitait plus.",
                "[Je|Il|Ils] [pliai|plia|plièrent] son écharpe en trois jusqu'à presser la laine contre [ma|sa|leur] poitrine.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [fixa|fixa|fixèrent] le lit défait sans bouger, les mains pendantes et vides le long du corps.",
                "[Il|Il|Elle|Ils|Elles] [commença|commença|commencèrent] une phrase, se brisa à mi-mot et [pressa|pressa|pressèrent] deux doigts contre [ses|ses|leurs] paupières.",
                "[Ses|Ses|Leurs] épaules s'arrondirent vers l'avant comme si l'air lui-même pesait trop lourd.",
                "[Il|Il|Elle|Ils|Elles] [parla|parla|parlèrent] dans un murmure plat et prudent, craignant qu'une voix plus haute ne le fende en deux.",
                "Un vide tranquille s'installa sur [son|son|leur] visage, bien pire que des larmes.",
            ],
        ),
        (
            "fr_rel_manip",
            "Relations, Attachement & Conflit",
            "Manipulation & Domination",
            ["manipulation", "domination", "emprise", "pouvoir", "contrôle"],
            [
                "Il déguisa la menace en inquiétude, [me|le|les] condamnant à paraître ingrat[-|-|e|s|es] si [je|il|ils] [refusais|refusait|refusaient].",
                "[Je|Il|Ils] [le|le|les] [vis|vit|virent] orienter toute la tablée vers son verdict tout en jouant la neutralité.",
                "Chaque concession que [je|il|ils] [faisais|faisait|faisaient] finissait par [me|le|les] laisser deux fois plus redevable.",
                "[Je|Il|Ils] [lui|lui|leur] [laissai|laissa|laissèrent] le maigre indice qu'il pêchait, pour lui laisser croire qu'il tenait le dessus.",
                "Il laissa le silence béant jusqu'à ce que [mes|ses|leurs] propres nerfs se hâtent de le combler.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [servit|servit|servirent] le vin en premier, forçant l'autre convive à attendre son geste.",
                "[Il|Il|Elle|Ils|Elles] [s'adossa|s'adossa|s'adossèrent] et [attendit|attendit|attendirent], laissant la culpabilité faire le travail à [sa|sa|leur] place.",
                "[Il|Il|Elle|Ils|Elles] [offrit|offrit|offrirent] un sourire compatissant qui renvoyait discrètement toute la faute sur ses genoux.",
                "[Il|Il|Elle|Ils|Elles] [resta|resta|restèrent] debout pendant que les autres demeuraient assis, parlant bas afin que chaque nuque se tende.",
                "[Il|Il|Elle|Ils|Elles] [glissa|glissa|glissèrent] un unique doute bien choisi dans la pièce et le [regarda|regarda|regardèrent] se répandre.",
            ],
        ),
        # =====================================================================
        # 8. CORPS, DOULEUR & SURVIE
        # =====================================================================
        (
            "fr_body_pain",
            "Corps, Douleur & Survie",
            "Blessure & Douleur aiguë",
            ["blessure", "douleur", "sang", "plaie", "souffrance"],
            [
                "Une brûlure blanche flambait le long de [mes|ses|leurs] côtes dès que [je|il|ils] [tentais|tentait|tentaient] plus d'une demi-bouffée d'air.",
                "Du sang chaud détrempa [ma|sa|leur] manche avant même que la morsure de la plaie n'arrive.",
                "[Ma|Sa|Leur] cheville se tordit à l'impact, lançant des éclairs nets jusque dans la hanche.",
                "[Je|Il|Ils] [mordis|mordit|mordirent] durement l'intérieur de [ma|sa|leur] joue pour ravaler un gémissement.",
                "[Mes|Ses|Leurs] doigts devinrent glissants et maladroits autour du bandage.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [siffla|siffla|sifflèrent] entre [ses|ses|leurs] dents serrées, pressant les deux paumes contre [son|son|leur] flanc.",
                "Un rouge vif perla entre [ses|ses|leurs] phalanges là où [il|il|elle|ils|elles] [comprimait|comprimait|comprimaient] le haut du bras.",
                "[Il|Il|Elle|Ils|Elles] [épargnait|épargnait|épargnaient] [sa|sa|leur] jambe gauche à chaque pas, la mâchoire nouée contre la boiterie.",
                "[Son|Son|Leur] visage devint blanc comme craie lorsque l'attelle serra l'os.",
                "[Il|Il|Elle|Ils|Elles] [s'appuya|s'appuya|s'appuyèrent] contre le pilier, le souffle court et haché.",
            ],
        ),
        (
            "fr_body_env",
            "Corps, Douleur & Survie",
            "Froid, Chaleur & Faim",
            ["froid", "chaleur", "faim", "soif", "survie"],
            [
                "Le gel mordit droit à travers [mes|ses|leurs] gants de laine jusqu'à rendre [mes|ses|leurs] pouces de bois.",
                "[Mes|Ses|Leurs] dents menaçaient de claquer ; [je|il|ils] [serrai|serra|serrèrent] les molaires jusqu'à la crampe.",
                "La sueur collait [ma|sa|leur] chemise à l'échine ; l'air avait le goût de la brique cuite.",
                "[Ma|Sa|Leur] langue semblait épaisse et sèche comme du vieux cuir contre le palais.",
                "Une morsure creuse rongeait sous [mes|ses|leurs] côtes, assez vive pour donner la nausée.",
            ],
            [
                "[Ses|Ses|Leurs] lèvres gardaient un reflet bleuté ; [il|il|elle|ils|elles] [fourra|fourra|fourrèrent] [ses|ses|leurs] mains nues sous [ses|ses|leurs] aisselles.",
                "[Il|Il|Elle|Ils|Elles] [frissonna|frissonna|frissonnèrent] violemment une fois avant de contraindre [ses|ses|leurs] épaules à l'immobilité.",
                "La sueur traçait des rigoles pâles sur [sa|sa|leur] nuque couverte de suie.",
                "[Il|Il|Elle|Ils|Elles] [déglutit|déglutit|déglutirent] à sec, passant la langue sur des lèvres gercées tout en lorgnant la gourde.",
                "[Il|Il|Elle|Ils|Elles] [rentra|rentra|rentrèrent] davantage la tête dans [son|son|leur] col humide, une fine vapeur montant de [ses|ses|leurs] cheveux.",
            ],
        ),
        (
            "fr_body_vertigo",
            "Corps, Douleur & Survie",
            "Vertige & Perte de repères",
            ["vertige", "étourdissement", "malaise", "désorientation"],
            [
                "Le parquet pencha de trente degrés sur la gauche sans avoir bougé d'un pouce.",
                "L'obscurité se referma depuis les bords de [ma|sa|leur] vue comme une tache d'encre.",
                "[Je|Il|Ils] [rattrapai|rattrapa|rattrapèrent] le mur des deux paumes en attendant que la pièce cesse de tourner.",
                "Un sifflement aigu emplit [mes|ses|leurs] oreilles, couvrant jusqu'à [mon|son|leur] propre souffle.",
                "Les voix [me|lui|leur] parvenaient ouatées et lentes, comme à travers une vitre épaisse.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [vacilla|vacilla|vacillèrent] sur place, jetant une main à l'aveugle vers le chambranle.",
                "[Ses|Ses|Leurs] yeux ne suivaient plus ma main ; [ses|ses|leurs] pupilles dérivaient dans le vague.",
                "[Il|Il|Elle|Ils|Elles] [cligna|cligna|clignèrent] fort des paupières et [secoua|secoua|secouèrent] la tête pour chasser le bourdonnement.",
                "[Ses|Ses|Leurs] genoux se dérobèrent net, [le|le|la|les|les] forçant à s'asseoir sur la dernière marche.",
                "[Il|Il|Elle|Ils|Elles] [appuya|appuya|appuyèrent] le front contre le plâtre frais, attendant que la nausée passe.",
            ],
        ),
        (
            "fr_body_tics",
            "Corps, Douleur & Survie",
            "Geste nerveux & Tic corporel",
            ["tic", "geste nerveux", "nervosité", "impatience", "stress"],
            [
                "[Je|Il|Ils] [fis|fit|firent] claquer le couvercle de la montre à gousset trois fois avant de [m'en apercevoir|s'en apercevoir|s'en apercevoir].",
                "[Mon|Son|Leur] talon rebondissait régulièrement sous le banc, plus vite que [mon|son|leur] pouls.",
                "[Je|Il|Ils] [déchirai|déchira|déchirèrent] le coin de la serviette en fines bandes inutiles.",
                "[Mon|Son|Leur] pouce frottait le même point usé sur la garde jusqu'à irriter la peau.",
                "[Je|Il|Ils] [vérifiai|vérifia|vérifièrent] le loquet deux fois alors même que [j'avais|il avait|elle avait|ils avaient|elles avaient] entendu le pêne tomber.",
            ],
            [
                "[Il|Il|Elle|Ils|Elles] [tapotait|tapotait|tapotaient] sans bruit deux doigts contre [son|son|leur] genou sur un rythme serré.",
                "[Il|Il|Elle|Ils|Elles] [remontait|remontait|remontaient] [ses|ses|leurs] lunettes sur l'arête du nez toutes les quelques secondes.",
                "[Il|Il|Elle|Ils|Elles] [décollait|décollait|décollaient] l'étiquette humide de la bouteille lambeau par lambeau sans baisser les yeux.",
                "[Il|Il|Elle|Ils|Elles] [faisait|faisait|faisaient] tourner l'anneau d'argent autour de [sa|sa|leur] phalange, sans jamais s'arrêter.",
                "[Il|Il|Elle|Ils|Elles] [jeta|jeta|jetèrent] deux coups d'œil à [sa|sa|leur] montre en moins d'une minute.",
            ],
        ),
        (
            "fr_body_wake",
            "Corps, Douleur & Survie",
            "Réveil & Retour à soi",
            ["réveil", "conscience", "retour à soi", "survie", "matin"],
            [
                "Le jour força lentement [mes|ses|leurs] paupières, ramenant une douleur sourde derrière les tempes.",
                "[Je|Il|Ils] [revins|revint|revinrent] à [moi|lui|eux] morceau par morceau : d'abord le froid de la pierre, puis l'odeur de paille humide.",
                "[Mes|Ses|Leurs] yeux s'ouvrirent grand avant même que [je|il|ils] [me rappelle|se rappelle|se rappellent] dans quelle ville [je|il|ils] [me trouvais|se trouvait|se trouvaient].",
                "[J'aspirai|Il aspira|Elle aspira|Ils aspirèrent|Elles aspirèrent] une brusque goulée d'air, les doigts crispés sur la couverture.",
                "[Je|Il|Ils] [me hissai|se hissa|se hissèrent] sur des coudes douloureux et [attendis|attendit|attendirent] que [mon|son|leur] pouls retombe.",
            ],
            [
                "[Ses|Ses|Leurs] paupières battirent une fois, deux fois, avant que [son|son|leur] regard n'accroche vaguement les chevrons.",
                "[Il|Il|Elle|Ils|Elles] [bougea|bougea|bougèrent] avec un raclement rauque, passant un bras lourd en travers des yeux.",
                "[Il|Il|Elle|Ils|Elles] [se redressa|se redressa|se redressèrent] d'un seul bloc violent, les poumons luttant pour trouver l'air.",
                "[Ses|Ses|Leurs] doigts tressaillirent sur le drap avant que [ses|ses|leurs] yeux ne s'ouvrent lentement.",
                "[Il|Il|Elle|Ils|Elles] [laissa|laissa|laissèrent] échapper un long souffle grave et [roula|roula|roulèrent] sur un coude en grimaçant.",
            ],
        ),
    ]


def _entries() -> list[dict]:
    entries: list[dict] = []
    for prefix, category, subcategory, tags_fr, main_tmpls, other_tmpls in _specs():
        for i, tmpl in enumerate(main_tmpls, start=1):
            forms = _render_forms(tmpl)
            entries.append(
                {
                    "id": f"{prefix}_m_{i:02d}",
                    "pov": "MAIN POV",
                    "category": category,
                    "subcategory": subcategory,
                    "text": forms["Je"],
                    "forms": forms,
                    "tags_fr": tags_fr,
                    "favorite": False,
                    "custom": False,
                }
            )
        for i, tmpl in enumerate(other_tmpls, start=1):
            forms = _render_forms(tmpl)
            entries.append(
                {
                    "id": f"{prefix}_o_{i:02d}",
                    "pov": "POV AUTRE",
                    "category": category,
                    "subcategory": subcategory,
                    "text": forms["Il"],
                    "forms": forms,
                    "tags_fr": tags_fr,
                    "favorite": False,
                    "custom": False,
                }
            )
    return entries


def generate_expressions_fr_file(path: Path = EXPRESSIONS_FR_PATH) -> int:
    """Write `expressions_fr.json`, preserving existing favorite flags and custom user entries."""
    existing_fav_ids: set[str] = set()
    custom_entries: list[dict] = []
    if path.exists():
        try:
            old = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(old, list):
                for item in old:
                    if not isinstance(item, dict):
                        continue
                    if item.get("custom"):
                        custom_entries.append(item)
                    elif item.get("favorite") and item.get("id"):
                        existing_fav_ids.add(item["id"])
        except Exception:
            pass

    entries = _entries()
    for item in entries:
        if item["id"] in existing_fav_ids:
            item["favorite"] = True

    merged = custom_entries + entries
    path.write_text(json.dumps(merged, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Generated {path} with {len(merged)} French expressions ({len(custom_entries)} custom preserved).")
    return len(merged)


if __name__ == "__main__":
    generate_expressions_fr_file()
