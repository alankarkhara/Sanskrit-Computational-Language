//! SLP1 labels for the `arTa` values of Lisp expressions.
//!
//! The artha enums are named in Rust style (`TasyaApatyam`). In an expression we spell them as the
//! sūtras do: SLP1, one hyphen between words, with the sandhi undone (`tasya-apatyam`). The enums
//! themselves are unchanged, and their Rust names are still accepted as aliases.
use crate::args::{DhatuArtha, KrtArtha, SamasaArtha, StriArtha, TaddhitaArtha};
use TaddhitaArtha::*;

/// The label of each `KrtArtha`. Keep in sync with `KrtArtha::iter`.
pub const KRT_ARTHA_LABELS: &[(KrtArtha, &str)] = &[
    (
        KrtArtha::TacchilaTaddharmaTatsadhukara,
        "tacCIla-tadDarma-tatsADukAra",
    ),
    (KrtArtha::Bhava, "BAva"),
    (KrtArtha::Murti, "mUrti"),
    (KrtArtha::Desha, "deSa"),
    (KrtArtha::Samjna, "saMjYA"),
    (KrtArtha::Shilpa, "Silpam"),
    (KrtArtha::Karta, "kartA"),
    (KrtArtha::Karana, "karaRa"),
    (KrtArtha::PervasiveAction, "pervasive-action"),
    (KrtArtha::EnemyAgent, "enemy-agent"),
    (KrtArtha::SacrificialPrincipal, "sacrificial-principal"),
    (KrtArtha::PraiseDeserving, "praise-deserving"),
    (KrtArtha::DifficultOrDense, "difficult-or-dense"),
    (KrtArtha::HairHorripilation, "hair-horripilation"),
    (KrtArtha::HandInstrument, "hand-instrument"),
    (KrtArtha::RitualComponent, "ritual-component"),
    (KrtArtha::Mind, "mind"),
    (KrtArtha::Darkness, "darkness"),
    (KrtArtha::Chief, "chief"),
    (KrtArtha::Soma, "soma"),
];

/// The label of each `DhatuArtha`, spelled as in the sutras. Keep in sync with `DhatuArtha`.
pub const DHATU_ARTHA_LABELS: &[(DhatuArtha, &str)] = &[
    (DhatuArtha::Vidhunana, "viDUnane"),
    (DhatuArtha::Snehavipatana, "snehavipAtane"),
    (DhatuArtha::Hetubhaya, "hetuBaye"),
    (DhatuArtha::Gati, "gatO"),
];

/// The label of each `StriArtha`. Keep in sync with `StriArtha`.
pub const STRI_ARTHA_LABELS: &[(StriArtha, &str)] =
    &[(StriArtha::VayasiPrathame, "vayasi-praTame")];

/// The label of each `SamasaArtha`. Keep in sync with `SamasaArtha`.
pub const SAMASA_ARTHA_LABELS: &[(SamasaArtha, &str)] = &[
    (SamasaArtha::Samjnayam, "saMjYAyAm"),
    (SamasaArtha::Akrosha, "AkroSa"),
    (SamasaArtha::Praise, "praise"),
    (SamasaArtha::Derision, "derision"),
    (SamasaArtha::ApproximateNumber, "approximate-number"),
    (SamasaArtha::NonAxle, "non-axle"),
    (SamasaArtha::LongitudinalExtent, "longitudinal-extent"),
    (SamasaArtha::PrincipalMember, "principal-member"),
    (SamasaArtha::ClassName, "class-name"),
    (SamasaArtha::InanimateComparison, "inanimate-comparison"),
    (SamasaArtha::EasternUsage, "eastern-usage"),
    (SamasaArtha::RegionalBrahmin, "regional-brahmin"),
    (SamasaArtha::WoodenImplement, "wooden-implement"),
    (SamasaArtha::SmallQuantity, "small-quantity"),
    (SamasaArtha::Resemblance, "resemblance"),
    (SamasaArtha::LifeStage, "life-stage"),
    (SamasaArtha::NamedMountain, "named-mountain"),
    (SamasaArtha::BodyPart, "body-part"),
    (SamasaArtha::CompletedWeaving, "completed-weaving"),
    (SamasaArtha::AgeByTeeth, "age-by-teeth"),
    (SamasaArtha::PrefixedPath, "prefixed-path"),
    (SamasaArtha::AltarExtent, "altar-extent"),
    (SamasaArtha::PrincipalOrdinal, "principal-ordinal"),
    (SamasaArtha::HunterWound, "hunter-wound"),
    (SamasaArtha::ReciprocalAction, "reciprocal-action"),
    (SamasaArtha::PairedInstrument, "paired-instrument"),
    (SamasaArtha::NamedFeminineFoot, "named-feminine-foot"),
    (SamasaArtha::NonResidentGroup, "non-resident-group"),
    (SamasaArtha::QualityEntirety, "quality-entirety"),
    (SamasaArtha::MixedSubstance, "mixed-substance"),
    (SamasaArtha::NonNorthernPlace, "non-northern-place"),
    (SamasaArtha::PermanentBodyPart, "permanent-body-part"),
    (SamasaArtha::ForestMeaning, "forest-meaning"),
    (SamasaArtha::Superposed, "superposed"),
    (SamasaArtha::MeasureMeaning, "measure-meaning"),
    (SamasaArtha::InheritanceShare, "inheritance-share"),
    (SamasaArtha::Obstruction, "obstruction"),
    (SamasaArtha::Pretext, "pretext"),
    (SamasaArtha::WindShelter, "wind-shelter"),
    (SamasaArtha::FreshNonSeasonal, "fresh-non-seasonal"),
    (SamasaArtha::TradeDestinationOrGoods, "trade-destination-or-goods"),
    (SamasaArtha::FutureBenefit, "future-benefit"),
    (SamasaArtha::IntenseAffection, "intense-affection"),
    (SamasaArtha::OwnedProperty, "owned-property"),
    (SamasaArtha::Sovereignty, "sovereignty"),
    (SamasaArtha::Proximity, "proximity"),
    (SamasaArtha::QualityIntensification, "quality-intensification"),
    (SamasaArtha::ActionMeaning, "action-meaning"),
    (SamasaArtha::GroupMeaning, "group-meaning"),
    (SamasaArtha::NonTemporalLocation, "non-temporal-location"),
    (SamasaArtha::ExcludedRegion, "excluded-region"),
    (SamasaArtha::DayNightPart, "day-night-part"),
    (SamasaArtha::RecentAcquisition, "recent-acquisition"),
    (SamasaArtha::Craftsperson, "craftsperson"),
    (SamasaArtha::DutyEngagement, "duty-engagement"),
    (SamasaArtha::RitualDue, "ritual-due"),
    (SamasaArtha::FoodPurpose, "food-purpose"),
    (SamasaArtha::Livelihood, "livelihood"),
    (SamasaArtha::EasternGame, "eastern-game"),
    (SamasaArtha::AppointedOffice, "appointed-office"),
    (SamasaArtha::SacrificialRite, "sacrificial-rite"),
    (SamasaArtha::TeacherStudent, "teacher-student"),
    (SamasaArtha::BlessingName, "blessing-name"),
    (SamasaArtha::ActionByState, "action-by-state"),
    (SamasaArtha::Inability, "inability"),
    (SamasaArtha::QuantityOfMember, "quantity-of-member"),
    (SamasaArtha::ConstituentParts, "constituent-parts"),
    (SamasaArtha::Surrounding, "surrounding"),
    (SamasaArtha::SecondaryMember, "secondary-member"),
    (SamasaArtha::SubsequentMention, "subsequent-mention"),
    (SamasaArtha::Transcending, "transcending"),
    (SamasaArtha::NotConcealed, "not-concealed"),
    (SamasaArtha::Possibility, "possibility"),
    (SamasaArtha::FormerState, "former-state"),
    (SamasaArtha::GroupAssociation, "group-association"),
    (SamasaArtha::AndhakaVrishniRoyal, "andhaka-vrishni-royal"),
    (SamasaArtha::MaterialPurpose, "material-purpose"),
    (SamasaArtha::Undiminished, "undiminished"),
    (SamasaArtha::PassiveAction, "passive-action"),
    (SamasaArtha::AssemblyNotBuilding, "assembly-not-building"),
    (SamasaArtha::UshinaraSettlement, "ushinara-settlement"),
    (SamasaArtha::DivinePair, "divine-pair"),
    (SamasaArtha::ActionCounting, "action-counting"),
    (SamasaArtha::InterveningMaterial, "intervening-material"),
    (SamasaArtha::QualityNegation, "quality-negation"),
    (SamasaArtha::QualityNegationOtherPurpose, "quality-negation-other-purpose"),
    (SamasaArtha::PriorAction, "prior-action"),






];

/// The label of each `TaddhitaArtha`. Keep in sync with `TaddhitaArtha::iter`.
pub const TADDHITA_ARTHA_LABELS: &[(TaddhitaArtha, &str)] = &[
    (TasyaApatyam, "tasya-apatyam"),
    (TasyaApatyamTannamika, "tasya-apatyam-tannAmika"),
    (Gotra, "gotram"),
    (Jatau, "jAtO"),
    (Janapada, "janapadaH"),
    (TenaRaktam, "tena-raktam"),
    (SamskrtamBhaksha, "saMskftam-BakzAH"),
    (SaAsyaDevata, "sA-asya-devatA"),
    (TasyaSamuha, "tasya-samUhaH"),
    (TasyaVishayoDeshe, "tasya-vizayaH-deSe"),
    (TadAdhiteTadVeda, "tad-aDIte-tad-veda"),
    (Caturarthika, "caturarTika"),
    (Sheshe, "SezE"),
    (TatraJata, "tatra-jAtaH"),
    (TatraKrtaLabdhaKritaKushala, "tatra-kfta-labDa-krIta-kuSala"),
    (TatraPrayabhava, "tatra-prAyaBava"),
    (TatraSambhute, "tatra-saMBUte"),
    (TatraBhava, "tatra-BavaH"),
    (TataAgata, "tata-Agata"),
    (AsyaNivasa, "asya-nivAsaH"),
    (Bhakti, "BaktiH"),
    (TenaProktam, "tena-proktam"),
    (TenaKrte, "tena-kfte"),
    (TasyaIdam, "tasya-idam"),
    (TasyaVikara, "tasya-vikAraH"),
    (TasyaAvayava, "tasya-avayavaH-prARyozaDivfkzeByaH"),
    (TenaDivyatiJayatiJitam, "tena-dIvyati-jayati-jitam"),
    (TenaSamskrtam, "tena-saMskftam"),
    (TenaTarati, "tena-tarati"),
    (TenaCarati, "tena-carati"),
    (TenaJivati, "tena-jIvati"),
    (TenaHarati, "tena-harati"),
    (TenaNirvrtte, "tena-nirvftte"),
    (TenaSamsrshte, "tena-saMsfzwe"),
    (TenaUpasikte, "tena-upasikte"),
    (Vartate, "vartate"),
    (PrayacchatiGarhyam, "prayacCati-garhyam"),
    (Unchati, "uYCati"),
    (TadRakshati, "tad-rakzati"),
    (Karoti, "karoti"),
    (Hanti, "hanti"),
    (Grhnati, "gfhRAti"),
    (Carati, "carati"),
    (Eti, "eti"),
    (Samavaiti, "samavEti"),
    (Pashyati, "paSyati"),
    (TasyaDharmyam, "tasya-Darmyam"),
    (TadAsyaPanyam, "tad-asya-paRyam"),
    (Praharanam, "praharaRam"),
    (Avakraya, "avakrayaH"),
    (Shilpam, "Silpam"),
    (Mati, "matiH"),
    (Shilam, "SIlam"),
    (KarmaAdhyayaneVrttam, "karma-aDyayane-vfttam"),
    (HitamBhaksha, "hitam-BakzAH"),
    (TadAsmaiDiyateNiyuktam, "tad-asmE-dIyate-niyuktam"),
    (Niyuktam, "niyuktam"),
    (Vyavaharati, "vyavaharati"),
    (Vasati, "vasati"),
    (TadVahati, "tad-vahati"),
    (TadVidhyati, "tad-viDyati"),
    (Labdha, "labDa"),
    (Gata, "gata"),
    (AsminDrshyam, "asmin-dfSyam"),
    (AsyaAbarhi, "asya-Abarhi"),
    (Samyukta, "saMyukta"),
    (Anapeta, "anapeta"),
    (Nirmita, "nirmita"),
    (Priya, "priya"),
    (TatraSadhu, "tatra-sADuH"),
    (TatraVasi, "tatra-vAsin"),
    (TasmaiHitam, "tasmE-hitam"),
    (TadarthamVikrtehPrakrtau, "tadartham-vikfteH-prakftO"),
    (TadAsyaTadAsminSyat, "tad-asya-tad-asmin-syAt"),
    (TenaKritam, "tena-krItam"),
    (TasyaNimittamSamyogotpattau, "tasya-nimittam-saMyogotpattO"),
    (TasyaIshvara, "tasya-ISvaraH"),
    (TatraVidita, "tatra-viditaH"),
    (TasyaVapa, "tasya-vApaH"),
    (
        TadAsminVrddhiAyaLabhaSulkaUpada,
        "tad-asmin-vfdDi-Aya-laBa-Sulka-upadA",
    ),
    (TadDharatiVahatiAvahati, "tad-Darati-vahati-Avahati"),
    (SambhavatiAharatiPacati, "saMBavati-Aharati-pacati"),
    (TadAsyaParimanam, "tad-asya-parimAnam"),
    (TadArhati, "tad-arhati"),
    (TadVartayati, "tad-vartayati"),
    (Apanna, "Apanna"),
    (Gacchati, "gacCati"),
    (AbhigamanamArhati, "aBigamanam-arhati"),
    (Ahrtam, "Ahftam"),
    (TenaNirvrttam, "tena-nirvfttam"),
    (TamAdhisteBhrtoBhutoBhavi, "tam-aDizwaH-BftaH-BUtaH-BAvI"),
    (Vayasi, "vayasi"),
    (TenaTulyam, "tena-tulyam"),
    (TatraIva, "tatra-iva"),
    (TasyaIva, "tasya-iva"),
    (TadArham, "tad-arham"),
    (TasyaBhava, "tasya-BAvaH"),
    (TasyaKarman, "tasya-karma"),
    (GunavacanaBhava, "guRavacana-BAvaH"),
    (GunavacanaKarman, "guRavacana-karma"),
    (DhanyanamBhavaneKshetre, "DAnyAnAm-Bavane-kzetre"),
    (Krta, "kfta"),
    (Darshana, "darSana"),
    (Vyapnoti, "vyApnoti"),
    (Prapnoti, "prApnoti"),
    (TadAnubhavati, "tad-anuBavati"),
    (Gami, "gamin"),
    (AlamGami, "alam-gamin"),
    (BhutaPurva, "BUta-pUrva"),
    (EkahaGama, "ekAha-gama"),
    (TasyaPakamula, "tasya-pAka-mUla"),
    (TasyaMula, "tasya-mUla"),
    (TenaVitta, "tena-vitta"),
    (TadAsyaSamjatam, "tad-asya-saYjAtam"),
    (TadAsyaPramanam, "tad-asya-pramARam"),
    (Parimana, "parimARa"),
    (Avasana, "avasAna"),
    (Adhika, "adhika"),
    (Nimana, "nimAna"),
    (Purana, "pUraRa"),
    (TatraKushala, "tatra-kuSala"),
    (TatraKama, "tatra-kAma"),
    (TatraAdyuna, "tatra-Adyuna"),
    (TatraParijata, "tatra-parijAta"),
    (Hari, "hari"),
    (AciraApahrta, "acira-apahfta"),
    (Karin, "kArin"),
    (Anvicchati, "anvicCati"),
    (Unmanah, "unmanAH"),
    (Drashtari, "draSwari"),
    (TadAsyaAstiAsmin, "tad-asya-asti-asmin"),
    (MatvarthaName, "matvartha-name"),
    (MatvarthaDisease, "matvartha-disease"),
    (MatvarthaSpecies, "matvartha-species"),
    (MatvarthaStudent, "matvartha-student"),
    (MatvarthaPlace, "matvartha-place"),
    (MatvarthaSovereignty, "matvartha-sovereignty"),
    (MatvarthaReproachfulSpeech, "matvartha-reproachful-speech"),
    (MatvarthaHymn, "matvartha-hymn"),
    (MatvarthaChapter, "matvartha-chapter"),
    (Prasita, "prasita"),
    (SpecificLocalName, "specific-local-name"),
    (ExcessQuantity, "excess-quantity"),
    (Kamita, "kamita"),
    (GroupLeader, "group-leader"),
    (CamelTether, "camel-tether"),
    (NamedDisease, "named-disease"),
    (NamedStapleFood, "named-staple-food"),
    (ShraddhaEaten, "shraddha-eaten"),
    (PreviouslyPerformed, "previously-performed"),
    (CompletedAction, "completed-action"),
    (Tracker, "tracker"),
    (MatvarthaForm, "matvartha-form"),
    (MatvarthaAge, "matvartha-age"),
    (MatvarthaWaterJoy, "matvartha-water-joy"),
    (MatvarthaPrideAuspiciousness, "matvartha-pride-auspiciousness"),
    (ImminentBirth, "imminent-birth"),
    (CowPaymentService, "cow-payment-service"),
    (Timid, "timid"),
    (ImproperAct, "improper-act"),
    (SevenStepFriendship, "seven-step-friendship"),
    (PreviousMilkGhee, "previous-milk-ghee"),
    (Separateness, "separateness"),
    (VedicOpponent, "vedic-opponent"),
    (AnnualConception, "annual-conception"),
    (TextAcquisitionOrdinal, "text-acquisition-ordinal"),
    (VedicStudy, "vedic-study"),
    (OtherFieldTreatment, "other-field-treatment"),
    (IndraSenseOrgan, "indra-sense-organ"),
    (AblativeOrigin, "ablative-origin"),
    (HonorificReference, "honorific-reference"),
    (NonTodayTime, "non-today-time"),
    (DayReference, "day-reference"),
    (VedicCause, "vedic-cause"),
    (DirectionalReference, "directional-reference"),
    (DirectionNearNonAblative, "direction-near-non-ablative"),
    (DirectionNonAblative, "direction-non-ablative"),
    (DirectionFarNonAblative, "direction-far-non-ablative"),
    (NumberRedistribution, "number-redistribution"),
    (OrdinalFraction, "ordinal-fraction"),
    (MeasureFraction, "measure-fraction"),
    (AnimalPartFraction, "animal-part-fraction"),
    (QualityDegree, "quality-degree"),
    (VedicAgentDegree, "vedic-agent-degree"),
    (ConciliatoryAffection, "conciliatory-affection"),
    (AffectionatePersonName, "affectionate-person-name"),
    (AffectionateSpeciesName, "affectionate-species-name"),
    (NamedResemblance, "named-resemblance"),
    (HumanResemblanceName, "human-resemblance-name"),
    (LivelihoodNonSaleImage, "livelihood-non-sale-image"),
    (NamedImage, "named-image"),
    (WorthyPerson, "worthy-person"),
    (CoincidentalResemblance, "coincidental-resemblance"),
    (NonLeaderAssociation, "non-leader-association"),
    (NonFeminineVratyaGroup, "non-feminine-vratya-group"),
    (AbundantSubject, "abundant-subject"),
    (RedGem, "red-gem"),
    (TemporaryRedness, "temporary-redness"),
    (DyedRed, "dyed-red"),
    (SpeechDirectedAction, "speech-directed-action"),
    (MedicinalSubstance, "medicinal-substance"),
    (ClassBearingIndividual, "class-bearing-individual"),
    (EquivalentPosition, "equivalent-position"),
    (DiseaseRemoval, "disease-removal"),
    (DistributiveUnits, "distributive-units"),
    (FineOrGrant, "fine-or-grant"),
    (NonDirectionFeminine, "non-direction-feminine"),
    (QuantityKaraka, "quantity-karaka"),
    (DistributiveKaraka, "distributive-karaka"),
    (SourceExceptLeaveDescend, "source-except-leave-descend"),
    (NonAgentConduct, "non-agent-conduct"),
    (NonAgentLossOrFault, "non-agent-loss-or-fault"),
    (GenitiveAllegiance, "genitive-allegiance"),
    (PervasiveTransformation, "pervasive-transformation"),
    (TransferOfControl, "transfer-of-control"),
    (AccusativeOrLocativePerson, "accusative-or-locative-person"),
    (SharePriceWage, "share-price-wage"),
    (NumberGroupStudy, "number-group-study"),
    (NumberClass, "number-class"),
    (NonAgeDuration, "non-age-duration"),
    (SentientYearDuration, "sentient-year-duration"),
    (SixtyNightGrain, "sixty-night-grain"),
    (TimeFeasibility, "time-feasibility"),
    (StudyDuration, "study-duration"),
    (SacrificeFee, "sacrifice-fee"),
    (GivenOrDoneAt, "given-or-done-at"),
    (GivenOrDoneBy, "given-or-done-by"),
    (EnhancementInstrument, "enhancement-instrument"),
    (CapacityFor, "capacity-for"),
    (BowCapability, "bow-capability"),
    (DueTime, "due-time"),
    (ProlongedTime, "prolonged-time"),
    (Purpose, "purpose"),
    (PurposeChurnOrStaff, "purpose-churn-or-staff"),
    (SingleHouseThief, "single-house-thief"),
    (SimultaneousOnsetEnd, "simultaneous-onset-end"),
    (VedicVerbalPrefix, "vedic-verbal-prefix"),
    (AbstractPriestOffice, "abstract-priest-office"),
    (AbstractSpeciesAge, "abstract-species-age"),
    (NonNamedPurchase, "non-named-purchase"),
    (ConventionalNumeral, "conventional-numeral"),
    (NamedBrahmanaMeasure, "named-brahmana-measure"),
    (SeasonPartResidence, "season-part-residence"),
    (DistrictDirectionalResidence, "district-directional-residence"),
    (EasternSettlementResidence, "eastern-settlement-residence"),
    (NonfutureYearDuration, "nonfuture-year-duration"),
    (HalfMeasurePurchase, "half-measure-purchase"),
    (NakshatraTime, "nakshatra-time"),




    (DigDeshaKala, "dik-deSa-kAla"),
    (Ajnate, "ajYAte"),
    (Kutsite, "kutsite"),
    (Anukampayam, "anukampAyAm"),
    (Tanutve, "tanutve"),
    (DvayorEka, "dvayoH-eka"),
    (BahunamEka, "bahUnAm-eka"),
    (Avakshepane, "avakzepaRe"),
    (Alpe, "alpe"),
    (Hrasve, "hrasve"),
    (IvePratikrtau, "ive-pratikftO"),
    (AyudhaJiviSangha, "AyuDa-jIvi-saNGa"),
    (AnatyantaGati, "anatyanta-gatO"),
    (Acchadana, "AcCAdana"),
    (Svarthe, "svArTe"),
    (Matsye, "matsye"),
    (KriyaAbhyavrttiGanana, "kriyA-aByAvftti-gaRana"),
    (PrakaraVacane, "prakAra-vacane"),
    (TatPrakrtaVacane, "tat-prakfta-vacane"),
    (Tadarthye, "tadarTye"),
    (Prashamsa, "praSaMsA"),
    (AbhutaTadbhava, "aBUta-tadBAve"),
];

/// Returns the label of `artha`.
pub fn krt_artha_label(artha: KrtArtha) -> &'static str {
    KRT_ARTHA_LABELS
        .iter()
        .find(|(a, _)| *a == artha)
        .map(|(_, l)| *l)
        .unwrap_or("")
}

/// Returns the label of `artha`.
pub fn taddhita_artha_label(artha: TaddhitaArtha) -> &'static str {
    TADDHITA_ARTHA_LABELS
        .iter()
        .find(|(a, _)| *a == artha)
        .map(|(_, l)| *l)
        .unwrap_or("")
}

/// Returns the artha whose label is `s`.
pub fn samasa_artha_from_label(s: &str) -> Option<SamasaArtha> {
    SAMASA_ARTHA_LABELS
        .iter()
        .find(|(_, l)| *l == s)
        .map(|(a, _)| *a)
}

/// Returns the artha whose label is `s`.
pub fn dhatu_artha_from_label(s: &str) -> Option<DhatuArtha> {
    DHATU_ARTHA_LABELS
        .iter()
        .find(|(_, l)| *l == s)
        .map(|(a, _)| *a)
}

/// Returns the artha whose label is `s`.
pub fn stri_artha_from_label(s: &str) -> Option<StriArtha> {
    STRI_ARTHA_LABELS
        .iter()
        .find(|(_, l)| *l == s)
        .map(|(a, _)| *a)
}

/// Returns the artha whose label is `s`.
pub fn krt_artha_from_label(s: &str) -> Option<KrtArtha> {
    KRT_ARTHA_LABELS
        .iter()
        .find(|(_, l)| *l == s)
        .map(|(a, _)| *a)
}

/// Returns the artha whose label is `s`.
pub fn taddhita_artha_from_label(s: &str) -> Option<TaddhitaArtha> {
    TADDHITA_ARTHA_LABELS
        .iter()
        .find(|(_, l)| *l == s)
        .map(|(a, _)| *a)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::HashSet;

    #[test]
    fn every_krt_artha_has_one_unique_label() {
        let labels: HashSet<_> = KRT_ARTHA_LABELS.iter().map(|(_, l)| *l).collect();
        assert_eq!(labels.len(), KRT_ARTHA_LABELS.len());
        assert_eq!(KRT_ARTHA_LABELS.len(), KrtArtha::iter().count());
        for (a, _) in KRT_ARTHA_LABELS {
            assert!(KrtArtha::iter().any(|x| x == *a), "{:?}", a);
        }
        for a in KrtArtha::iter() {
            assert_eq!(krt_artha_from_label(krt_artha_label(a)), Some(a));
        }
    }

    #[test]
    fn every_taddhita_artha_has_one_unique_label() {
        let labels: HashSet<_> = TADDHITA_ARTHA_LABELS.iter().map(|(_, l)| *l).collect();
        assert_eq!(labels.len(), TADDHITA_ARTHA_LABELS.len());
        assert_eq!(TADDHITA_ARTHA_LABELS.len(), TaddhitaArtha::iter().count());
        for a in TaddhitaArtha::iter() {
            let label = taddhita_artha_label(a);
            assert!(!label.is_empty(), "{:?}", a);
            assert_eq!(taddhita_artha_from_label(label), Some(a));
        }
    }

    #[test]
    fn labels_are_plain_slp1_words_joined_by_hyphens() {
        let all = KRT_ARTHA_LABELS
            .iter()
            .map(|(_, l)| *l)
            .chain(TADDHITA_ARTHA_LABELS.iter().map(|(_, l)| *l));
        for l in all {
            assert!(
                !l.is_empty()
                    && l.split('-').all(|w| {
                        !w.is_empty() && w.chars().all(|c| c.is_ascii_alphabetic())
                            || w.chars()
                                .all(|c| c.is_ascii_alphabetic() || c == 'M' || c == 'H')
                    }),
                "{}",
                l
            );
        }
    }
}
