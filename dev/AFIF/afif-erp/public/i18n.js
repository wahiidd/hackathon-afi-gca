// AFIF ERP: interface in French, Arabic or English, picked in the profile menu and remembered (localStorage 'erp-lang').
// The views keep their source strings (English or French); a MutationObserver translates every text node and the
// placeholder / title / aria-label attributes as they appear. Data from the data pool (titles, names, Arabic subjects)
// is matched exactly only, so it stays as it is. Afif's answers are never touched: Afif already writes in the chosen language.
// Arabic: to be reviewed by a native speaker.

export const LANGS = { fr: 'Français', ar: 'العربية', en: 'English' };
export let LANG = LANGS[localStorage.getItem('erp-lang')] ? localStorage.getItem('erp-lang') : 'fr';

// English source → [fr, ar]
const E = {
  // login and frame
  "AFI · appels d'offres, project follow-up and dashboard": ["AFI · appels d'offres, suivi des projets et tableau de bord", 'AFI · طلبات العروض ومتابعة المشاريع ولوحة القيادة'],
  'Username or email': ["Nom d'utilisateur ou e-mail", 'اسم المستخدم أو البريد الإلكتروني'],
  Password: ['Mot de passe', 'كلمة المرور'],
  'Sign in': ['Se connecter', 'تسجيل الدخول'],
  'Demo accounts (password = role name)': ['Comptes de démonstration (mot de passe = nom du rôle)', 'حسابات تجريبية (كلمة المرور = اسم الدور)'],
  'Wrong username or password': ["Nom d'utilisateur ou mot de passe incorrect", 'اسم المستخدم أو كلمة المرور غير صحيحة'],
  'Not signed in': ['Non connecté', 'لم يتم تسجيل الدخول'],
  Agent: ['Agent', 'عون'],
  Explorer: ['Explorateur', 'المستكشف'],
  Close: ['Fermer', 'إغلاق'],
  Chat: ['Discussion', 'المحادثة'],
  Profil: ['Profil', 'الملف الشخصي'],
  'Pick a feature on the left.': ['Choisissez une fonctionnalité à gauche.', 'اختر وظيفة من القائمة.'],
  'Loading…': ['Chargement…', 'جارٍ التحميل…'],
  'Data pool connected': ['Data pool connecté', 'مستودع البيانات متصل'],
  'Data pool unreachable': ['Data pool injoignable', 'مستودع البيانات غير متاح'],
  'Data pool': ['Data pool', 'مستودع البيانات'],
  'Afif agent': ['Agent Afif', 'الوكيل عفيف'],
  // features
  'My tasks': ['Mes tâches', 'مهامي'],
  'Opportunities (lots)': ['Opportunités (lots)', 'الفرص (المقاسم)'],
  'Follow-up': ['Suivi', 'المتابعة'],
  Projects: ['Projets', 'المشاريع'],
  'Distribute work': ['Répartir le travail', 'توزيع العمل'],
  Agents: ['Agents', 'الأعوان'],
  'Data pipelines': ['Pipelines de données', 'مسارات البيانات'],
  'Legal data': ['Données juridiques', 'البيانات القانونية'],
  Declarations: ['Déclarations', 'التصريحات'],
  Opportunities: ['Opportunités', 'الفرص'],
  // super admin
  "Manual trigger of the dedicated pipelines: العروض و المصادقات (annual plan + tender tracker) and the legal data. Each run re-reads AFI's files into the data pool.":
    ["Lancement manuel des pipelines dédiés : العروض و المصادقات (plan annuel + suivi des appels d'offres) et les données juridiques. Chaque exécution relit les fichiers de l'AFI dans le data pool.",
      'تشغيل يدوي للمسارات المخصصة: العروض و المصادقات (المخطط السنوي + متابعة طلبات العروض) والبيانات القانونية. كل تشغيل يعيد قراءة ملفات الوكالة في مستودع البيانات.'],
  Pipeline: ['Pipeline', 'المسار'],
  'Source id': ['Source', 'المصدر'],
  'Last success': ['Dernier succès', 'آخر نجاح'],
  State: ['État', 'الحالة'],
  'Run now': ['Lancer', 'تشغيل الآن'],
  'Running…': ['En cours…', 'جارٍ التشغيل…'],
  'Recent manual runs': ['Exécutions manuelles récentes', 'آخر التشغيلات اليدوية'],
  When: ['Quand', 'متى'],
  By: ['Par', 'بواسطة'],
  Result: ['Résultat', 'النتيجة'],
  'Rows read': ['Lignes lues', 'الأسطر المقروءة'],
  Changed: ['Modifiées', 'المعدّلة'],
  success: ['succès', 'نجاح'],
  failed: ['échec', 'فشل'],
  'never run': ['jamais lancé', 'لم يُشغَّل'],
  'No manual run yet.': ['Aucune exécution manuelle.', 'لا يوجد تشغيل يدوي بعد.'],
  'Unknown pipeline': ['Pipeline inconnu', 'مسار غير معروف'],
  'العروض و المصادقات: annual plan 2026': ['العروض و المصادقات : plan annuel 2026', 'العروض و المصادقات: المخطط السنوي 2026'],
  'العروض و المصادقات: tender tracker': ["العروض و المصادقات : suivi des appels d'offres", 'العروض و المصادقات: متابعة طلبات العروض'],
  'Legal data (thresholds, deadlines, penalties)': ['Données juridiques (seuils, délais, pénalités)', 'البيانات القانونية (العتبات، الآجال، الخطايا)'],
  'Offers and approvals: the 2026 annual procurement plan and the tender tracker, as loaded in the data pool.':
    ["Offres et approbations : le plan annuel de passation 2026 et le suivi des appels d'offres, tels que chargés dans le data pool.",
      'العروض والمصادقات: المخطط السنوي للشراءات 2026 ومتابعة طلبات العروض كما هي في مستودع البيانات.'],
  Id: ['Id', 'المعرّف'],
  ID: ['ID', 'المعرّف'],
  Subject: ['Objet', 'الموضوع'],
  Cost: ['Coût', 'الكلفة'],
  Duration: ['Durée', 'المدة'],
  Procedure: ['Procédure', 'الإجراء'],
  Funding: ['Financement', 'التمويل'],
  Zone: ['Zone', 'المنطقة'],
  Ref: ['Réf.', 'المرجع'],
  Amount: ['Montant', 'المبلغ'],
  Opening: ['Ouverture', 'فتح العروض'],
  Status: ['Statut', 'الحالة'],
  check: ['à vérifier', 'للتثبت'],
  ordinary: ["appel d'offres", 'طلب عروض'],
  simplified: ['simplifiée', 'مبسّط'],
  consultation: ['consultation', 'استشارة'],
  afi: ['AFI', 'الوكالة'],
  state: ['État', 'الدولة'],
  afi_foreign: ['AFI (étranger)', 'الوكالة (خارجي)'],
  signed: ['signé', 'ممضى'],
  'awarded awaiting contract': ['attribué, contrat en attente', 'مُسند في انتظار العقد'],
  unsuccessful: ['infructueux', 'غير مثمر'],
  'under evaluation': ['en évaluation', 'قيد التقييم'],
  published: ['publié', 'منشور'],
  framework: ['accord-cadre', 'اتفاق إطاري'],
  'not started': ['non démarré', 'لم ينطلق'],
  'Rules used for procurement: thresholds, deadlines and late-delivery penalties, each pointing to its text and article.':
    ['Règles utilisées pour les marchés : seuils, délais et pénalités de retard, chacune avec son texte et son article.',
      'القواعد المعتمدة في الصفقات: العتبات والآجال وخطايا التأخير، كل منها مع نصها وفصلها.'],
  Rule: ['Règle', 'القاعدة'],
  Kind: ['Type', 'النوع'],
  Summary: ['Résumé', 'الملخص'],
  'Text · article': ['Texte · article', 'النص · الفصل'],
  Checked: ['Vérifiée', 'مُتحقَّق منها'],
  verified: ['vérifiée', 'مُتحقَّق منها'],
  'to check': ['à vérifier', 'للتثبت'],
  deadline: ['délai', 'أجل'],
  penalty: ['pénalité', 'خطية'],
  procedure_step: ['étape de procédure', 'مرحلة إجرائية'],
  threshold: ['seuil', 'عتبة'],
  'A contractor or investor declared a project finished (or not). The agent received it and sent it here; applying it updates the project in the data pool.':
    ["Un titulaire ou un investisseur a déclaré un projet terminé (ou non). L'agent l'a reçue et transmise ici ; l'appliquer met à jour le projet dans le data pool.",
      'صرّح مقاول أو مستثمر بانتهاء مشروع (أو عدمه). تلقّاه العون وأحاله هنا؛ تطبيقه يحدّث المشروع في مستودع البيانات.'],
  Received: ['Reçue', 'تاريخ الاستلام'],
  Project: ['Projet', 'المشروع'],
  Party: ['Partie', 'الطرف'],
  Declared: ['Déclaré', 'المصرَّح به'],
  Comment: ['Commentaire', 'تعليق'],
  'Apply to data pool': ['Appliquer au data pool', 'تطبيق على مستودع البيانات'],
  'No declaration yet.': ['Aucune déclaration.', 'لا توجد تصريحات بعد.'],
  'No declaration.': ['Aucune déclaration.', 'لا توجد تصريحات.'],
  finished: ['terminé', 'منتهٍ'],
  'not finished': ['non terminé', 'غير منتهٍ'],
  'Declaration not found or already applied': ['Déclaration introuvable ou déjà appliquée', 'التصريح غير موجود أو سبق تطبيقه'],
  // appels d'offres
  "Appels d'offres created from an opportunity on a lot. Open one to add the candidatures received.":
    ["Appels d'offres créés à partir d'une opportunité sur un lot. Ouvrez-en un pour ajouter les candidatures reçues.",
      'طلبات عروض أُنشئت انطلاقًا من فرصة على مقسم. افتح واحدًا لإضافة الترشحات الواردة.'],
  'Open an appel d\'offre to compare scored candidatures and pick the winner.':
    ["Ouvrez un appel d'offres pour comparer les candidatures notées et choisir l'attributaire.", 'افتح طلب عروض لمقارنة الترشحات المقيَّمة واختيار الفائز.'],
  Title: ['Titre', 'العنوان'],
  Budget: ['Budget', 'الميزانية'],
  Candidatures: ['Candidatures', 'الترشحات'],
  'Created by': ['Créé par', 'أنشأه'],
  open: ['ouvert', 'مفتوح'],
  awarded: ['attribué', 'مُسند'],
  active: ['actif', 'نشط'],
  done: ['terminée', 'منجزة'],
  ok: ['ok', 'سليم'],
  winner: ['attributaire', 'الفائز'],
  libre: ['libre', 'حر'],
  contractor: ['titulaire', 'مقاول'],
  "No appel d'offre yet.": ["Aucun appel d'offres.", 'لا توجد طلبات عروض بعد.'],
  'No candidature yet.': ['Aucune candidature.', 'لا توجد ترشحات بعد.'],
  'Opportunity analysis': ["Analyse de l'opportunité", 'تحليل الفرصة'],
  Rank: ['Rang', 'الترتيب'],
  Contractor: ['Titulaire', 'المقاول'],
  Price: ['Prix', 'السعر'],
  Delay: ['Délai', 'الأجل'],
  'Price score': ['Note prix', 'تقييم السعر'],
  'Delay score': ['Note délai', 'تقييم الأجل'],
  Technical: ['Technique', 'التقني'],
  Score: ['Score', 'النتيجة'],
  'Score = average of price (lowest price / price), delay (shortest delay / delay) and technical mark, each 0–100. Computed by the ERP.':
    ["Score = moyenne du prix (prix le plus bas / prix), du délai (délai le plus court / délai) et de la note technique, chacun sur 0–100. Calculé par l'ERP.",
      'النتيجة = معدل السعر (أدنى سعر / السعر) والأجل (أقصر أجل / الأجل) والعدد التقني، كل منها من 0 إلى 100. يحسبها النظام.'],
  'Pick the winner': ["Choisir l'attributaire", 'اختيار الفائز'],
  Pick: ['Choisir', 'اختيار'],
  'Follow-up agent': ['Agent de suivi', 'عون المتابعة'],
  'Project start': ['Début du projet', 'بداية المشروع'],
  'Award to selected contractor': ['Attribuer au titulaire choisi', 'الإسناد للمقاول المختار'],
  'Creates the contractor project with 4 planned checkpoints.': ['Crée le projet du titulaire avec 4 points de contrôle prévus.', 'يُنشئ مشروع المقاول مع 4 نقاط مراقبة مبرمجة.'],
  'Add a candidature': ['Ajouter une candidature', 'إضافة ترشح'],
  'Price (TND)': ['Prix (DT)', 'السعر (د.ت)'],
  'Delay (days)': ['Délai (jours)', 'الأجل (أيام)'],
  'Technical mark (0–100)': ['Note technique (0–100)', 'العدد التقني (0–100)'],
  'Add candidature': ['Ajouter la candidature', 'إضافة الترشح'],
  'The ERP computes the score; the admin picks the winner.': ["L'ERP calcule le score ; l'admin choisit l'attributaire.", 'يحسب النظام النتيجة ويختار المشرف الفائز.'],
  'Price and delay must be positive numbers': ['Le prix et le délai doivent être des nombres positifs', 'يجب أن يكون السعر والأجل أعدادًا موجبة'],
  'Technical mark must be between 0 and 100': ['La note technique doit être entre 0 et 100', 'يجب أن يكون العدد التقني بين 0 و100'],
  'Contractor name is required': ['Le nom du titulaire est obligatoire', 'اسم المقاول إجباري'],
  'Pick an active agent': ['Choisissez un agent actif', 'اختر عونًا نشطًا'],
  'Pick an active follow-up agent': ['Choisissez un agent de suivi actif', 'اختر عون متابعة نشطًا'],
  'Candidature not found': ['Candidature introuvable', 'الترشح غير موجود'],
  // projects
  'Projects you follow. Record each checkpoint update, confirm the alerts the ERP proposes, and pass on declarations.':
    ["Les projets que vous suivez. Enregistrez chaque mise à jour de point de contrôle, confirmez les alertes proposées par l'ERP et transmettez les déclarations.",
      'المشاريع التي تتابعها. سجّل كل تحيين عند نقطة المراقبة، وأكّد التنبيهات التي يقترحها النظام، وأحِل التصريحات.'],
  'All projects: libre (investor on a lot) and contractor (winner of an appel d\'offre).':
    ["Tous les projets : libre (investisseur sur un lot) et titulaire (attributaire d'un appel d'offres).", 'كل المشاريع: حر (مستثمر على مقسم) ومقاول (فائز بطلب عروض).'],
  'New project libre': ['Nouveau projet libre', 'مشروع حر جديد'],
  Investor: ['Investisseur', 'المستثمر'],
  'Zone code': ['Code de zone', 'رمز المنطقة'],
  'Lot id': ['Id du lot', 'معرّف المقسم'],
  'Budget (TND)': ['Budget (DT)', 'الميزانية (د.ت)'],
  Start: ['Début', 'البداية'],
  'Planned end': ['Fin prévue', 'النهاية المبرمجة'],
  'Create project': ['Créer le projet', 'إنشاء المشروع'],
  'Recorded from what the investor told AFI.': ["Saisi d'après ce que l'investisseur a dit à l'AFI.", 'مسجّل حسب ما صرّح به المستثمر للوكالة.'],
  Type: ['Type', 'النوع'],
  Quality: ['Qualité', 'الجودة'],
  'Predicted end': ['Fin projetée', 'النهاية المتوقعة'],
  'No project yet.': ['Aucun projet.', 'لا توجد مشاريع بعد.'],
  'Start → planned end': ['Début → fin prévue', 'البداية ← النهاية المبرمجة'],
  'Scope index': ['Indice de périmètre', 'مؤشر الإنجاز'],
  'Cost index': ['Indice de coût', 'مؤشر الكلفة'],
  'Duration index': ['Indice de durée', 'مؤشر المدة'],
  Alerts: ['Alertes', 'التنبيهات'],
  'No alert.': ['Aucune alerte.', 'لا توجد تنبيهات.'],
  'proposed by the ERP': ["proposée par l'ERP", 'مقترح من النظام'],
  'Confirm and send': ['Confirmer et envoyer', 'تأكيد وإرسال'],
  Dismiss: ['Écarter', 'استبعاد'],
  dismissed: ['écartée', 'مُستبعد'],
  Checkpoints: ['Points de contrôle', 'نقاط المراقبة'],
  Checkpoint: ['Point de contrôle', 'نقطة المراقبة'],
  Due: ['Échéance', 'الأجل'],
  'Target scope': ['Périmètre cible', 'الإنجاز المستهدف'],
  'Target cost': ['Coût cible', 'الكلفة المستهدفة'],
  Reported: ['Déclaré le', 'تاريخ التصريح'],
  Scope: ['Périmètre', 'الإنجاز'],
  Spent: ['Dépensé', 'المصروف'],
  'Record an update': ['Enregistrer une mise à jour', 'تسجيل تحيين'],
  'Report date': ['Date du rapport', 'تاريخ التقرير'],
  'Scope done (%)': ['Périmètre réalisé (%)', 'نسبة الإنجاز (%)'],
  'Cost spent (TND)': ['Coût dépensé (DT)', 'الكلفة المصروفة (د.ت)'],
  'Record update': ['Enregistrer', 'تسجيل التحيين'],
  'Declared status': ['Statut déclaré', 'الحالة المصرَّح بها'],
  Finished: ['Terminé', 'منتهٍ'],
  'Not finished': ['Non terminé', 'غير منتهٍ'],
  'Send to super admin': ['Envoyer au super admin', 'إرسال إلى المشرف العام'],
  'Declaration sent to the super admin.': ['Déclaration envoyée au super admin.', 'أُرسل التصريح إلى المشرف العام.'],
  'e.g. Unité de conditionnement': ['ex. Unité de conditionnement', 'مثال: وحدة تكييف'],
  'e.g. 931104': ['ex. 931104', 'مثال: 931104'],
  'e.g. Construction d\'une unité de stockage': ["ex. Construction d'une unité de stockage", 'مثال: بناء وحدة تخزين'],
  "What the contractor reported": ['Ce que le titulaire a déclaré', 'ما صرّح به المقاول'],
  "What the investor reported": ["Ce que l'investisseur a déclaré", 'ما صرّح به المستثمر'],
  "What the contractor declared": ['Ce que le titulaire a déclaré', 'ما صرّح به المقاول'],
  "What the investor declared": ["Ce que l'investisseur a déclaré", 'ما صرّح به المستثمر'],
  'From the contractor at the checkpoint. The ERP computes quality and proposes an alert if needed.':
    ["Données du titulaire au point de contrôle. L'ERP calcule la qualité et propose une alerte si besoin.", 'من المقاول عند نقطة المراقبة. يحسب النظام الجودة ويقترح تنبيهًا عند الحاجة.'],
  'From the investor at the checkpoint. The ERP computes quality and proposes an alert if needed.':
    ["Données de l'investisseur au point de contrôle. L'ERP calcule la qualité et propose une alerte si besoin.", 'من المستثمر عند نقطة المراقبة. يحسب النظام الجودة ويقترح تنبيهًا عند الحاجة.'],
  'Scope = actual / target scope · Cost = earned value (budget × scope %) / cost spent · Duration = planned days / actual days to the checkpoint. Quality = their average; below 70 or a predicted end after the planned end = deadline danger.':
    ["Périmètre = réalisé / cible · Coût = valeur acquise (budget × % réalisé) / coût dépensé · Durée = jours prévus / jours réels jusqu'au point de contrôle. Qualité = leur moyenne ; sous 70 ou fin projetée après la fin prévue = échéance en danger.",
      'الإنجاز = المنجز / المستهدف · الكلفة = القيمة المكتسبة (الميزانية × نسبة الإنجاز) / الكلفة المصروفة · المدة = الأيام المبرمجة / الأيام الفعلية حتى نقطة المراقبة. الجودة = معدلها؛ أقل من 70 أو نهاية متوقعة بعد النهاية المبرمجة = خطر على الأجل.'],
  'Budget and duration must be positive numbers': ['Le budget et la durée doivent être des nombres positifs', 'يجب أن تكون الميزانية والمدة أعدادًا موجبة'],
  'Budget must be a positive number': ['Le budget doit être un nombre positif', 'يجب أن تكون الميزانية عددًا موجبًا'],
  'Planned end must be after the start date': ['La fin prévue doit être après la date de début', 'يجب أن تكون النهاية المبرمجة بعد تاريخ البداية'],
  'Title and investor name are required': ["Le titre et le nom de l'investisseur sont obligatoires", 'العنوان واسم المستثمر إجباريان'],
  'Title is required': ['Le titre est obligatoire', 'العنوان إجباري'],
  'Cost spent must be 0 or more': ['Le coût dépensé doit être positif ou nul', 'يجب أن تكون الكلفة المصروفة 0 أو أكثر'],
  'Pick a checkpoint of this project': ['Choisissez un point de contrôle de ce projet', 'اختر نقطة مراقبة من هذا المشروع'],
  'Project is finished': ['Le projet est terminé', 'المشروع منتهٍ'],
  'Report date is before the project start': ['La date du rapport est avant le début du projet', 'تاريخ التقرير قبل بداية المشروع'],
  'Report date must be YYYY-MM-DD': ['La date du rapport doit être au format AAAA-MM-JJ', 'يجب أن يكون تاريخ التقرير بصيغة YYYY-MM-DD'],
  'Scope must be between 0 and 100 %': ['Le périmètre doit être entre 0 et 100 %', 'يجب أن يكون الإنجاز بين 0 و100 %'],
  'Status must be finished or not_finished': ['Le statut doit être terminé ou non terminé', 'يجب أن تكون الحالة منتهٍ أو غير منتهٍ'],
  'Alert not found or already decided': ['Alerte introuvable ou déjà traitée', 'التنبيه غير موجود أو سبق البت فيه'],
  'Not found': ['Introuvable', 'غير موجود'],
  'Task not found': ['Tâche introuvable', 'المهمة غير موجودة'],
  'Proposal not found or already handled': ['Proposition introuvable ou déjà traitée', 'المقترح غير موجود أو سبقت معالجته'],
  'action must be send or dismiss': ["l'action doit être envoyer ou écarter", 'يجب أن يكون الإجراء إرسالًا أو استبعادًا'],
  'Message is empty': ['Le message est vide', 'الرسالة فارغة'],
  'Unknown dashboard': ['Tableau de bord inconnu', 'لوحة قيادة غير معروفة'],
  // tasks, team
  'Work the admin gave you.': ["Le travail que l'admin vous a confié.", 'العمل الذي أسنده إليك المشرف.'],
  Task: ['Tâche', 'المهمة'],
  About: ['Objet', 'حول'],
  Given: ['Confiée le', 'تاريخ الإسناد'],
  'see lots': ['voir les lots', 'عرض المقاسم'],
  'Mark done': ['Marquer terminée', 'تعليم كمنجزة'],
  'No task.': ['Aucune tâche.', 'لا توجد مهام.'],
  'Give each agent work: analyse lots and launch appels d\'offres (task 1) or follow a project (task 2).':
    ["Confiez du travail à chaque agent : analyser des lots et lancer des appels d'offres (tâche 1) ou suivre un projet (tâche 2).",
      'أسند العمل لكل عون: تحليل المقاسم وإطلاق طلبات العروض (المهمة 1) أو متابعة مشروع (المهمة 2).'],
  "Task 1 · analyse lots and create an appel d'offre": ["Tâche 1 · analyser des lots et créer un appel d'offres", 'المهمة 1 · تحليل المقاسم وإنشاء طلب عروض'],
  'Task 2 · follow up a project': ['Tâche 2 · suivre un projet', 'المهمة 2 · متابعة مشروع'],
  Any: ['Toutes', 'الكل'],
  Note: ['Note', 'ملاحظة'],
  'Assign task': ['Assigner la tâche', 'إسناد المهمة'],
  "A follow-up task also makes the agent the project's follow-up agent.": ["Une tâche de suivi fait aussi de l'agent l'agent de suivi du projet.", 'مهمة المتابعة تجعل العون أيضًا عون متابعة المشروع.'],
  'Pick a task kind': ['Choisissez un type de tâche', 'اختر نوع المهمة'],
  'Agent not found': ['Agent introuvable', 'العون غير موجود'],
  'Demo: change how many agents you have. New agents sign in with password': ["Démo : changez le nombre d'agents. Les nouveaux agents se connectent avec le mot de passe", 'تجربة: غيّر عدد الأعوان. يدخل الأعوان الجدد بكلمة المرور'],
  Username: ["Nom d'utilisateur", 'اسم المستخدم'],
  'Display name': ['Nom affiché', 'الاسم المعروض'],
  'Add agent': ['Ajouter un agent', 'إضافة عون'],
  Email: ['E-mail', 'البريد الإلكتروني'],
  'Open tasks': ['Tâches ouvertes', 'المهام المفتوحة'],
  Remove: ['Retirer', 'سحب'],
  Restore: ['Restaurer', 'استرجاع'],
  'This username is taken': ["Ce nom d'utilisateur est déjà pris", 'اسم المستخدم مستعمل'],
  'Username: 3-30 letters, digits, . _ -': ["Nom d'utilisateur : 3 à 30 lettres, chiffres, . _ -", 'اسم المستخدم: من 3 إلى 30 حرفًا أو رقمًا أو . _ -'],
  // opportunities
  "Task 1: look at AFI's available lots, analyse what is missing, and create an appel d'offre to prepare something AFI can sell (storage unit, road, building…).":
    ["Tâche 1 : regarder les lots disponibles de l'AFI, analyser ce qui manque et créer un appel d'offres pour préparer quelque chose que l'AFI pourra vendre (unité de stockage, route, bâtiment…).",
      'المهمة 1: الاطلاع على مقاسم الوكالة المتاحة وتحليل ما ينقص وإنشاء طلب عروض لتهيئة ما يمكن للوكالة بيعه (وحدة تخزين، طريق، بناية…).'],
  'Pick a zone…': ['Choisir une zone…', 'اختر منطقة…'],
  'Pick a zone to see its available lots.': ['Choisissez une zone pour voir ses lots disponibles.', 'اختر منطقة لعرض مقاسمها المتاحة.'],
  'Available lots': ['Lots disponibles', 'المقاسم المتاحة'],
  'Available area': ['Surface disponible', 'المساحة المتاحة'],
  Lot: ['Lot', 'المقسم'],
  Area: ['Surface', 'المساحة'],
  Sector: ['Secteur', 'القطاع'],
  Use: ['Usage', 'الاستعمال'],
  'Create the appel d\'offre': ["Créer l'appel d'offres", 'إنشاء طلب العروض'],
  'Annual plan line (optional)': ['Ligne du plan annuel (facultatif)', 'سطر المخطط السنوي (اختياري)'],
  None: ['Aucune', 'بدون'],
  'Duration (days)': ['Durée (jours)', 'المدة (أيام)'],
  "Create appel d'offre": ["Créer l'appel d'offres", 'إنشاء طلب العروض'],
  'New from a lot': ['Nouveau depuis un lot', 'جديد انطلاقًا من مقسم'],
  days: ['jours', 'أيام'],
  'Pick a lot in the list (optional)': ['Choisissez un lot dans la liste (facultatif)', 'اختر مقسمًا من القائمة (اختياري)'],
  'What is missing on this lot and why AFI should prepare it': ["Ce qui manque sur ce lot et pourquoi l'AFI devrait le préparer", 'ما الذي ينقص هذا المقسم ولماذا على الوكالة تهيئته'],
};

// French source → [en, ar]
const F = {
  AFIF: ['AFIF', 'AFIF'],
  Fonctionnalités: ['Features', 'الوظائف'],
  'Mes projets': ['My projects', 'مشاريعي'],
  Projets: ['Projects', 'المشاريع'],
  'Thème clair / sombre': ['Light / dark theme', 'المظهر فاتح / داكن'],
  'Se déconnecter': ['Sign out', 'تسجيل الخروج'],
  Langue: ['Language', 'اللغة'],
  'Super admin · PDG': ['Super admin · CEO', 'المشرف العام · الرئيس المدير العام'],
  'Admin · DG': ['Admin · Director General', 'المشرف · المدير العام'],
  "Appels d'offres": ['Calls for tenders', 'طلبات العروض'],
  'Tableaux de bord': ['Dashboards', 'لوحات القيادة'],
  'Portefeuille des marchés': ['Contract portfolio', 'محفظة الصفقات'],
  Finances: ['Finances', 'المالية'],
  Planification: ['Planning', 'التخطيط'],
  'Risques et décisions': ['Risks and decisions', 'المخاطر والقرارات'],
  'Plan de passation – conformité': ['Procurement plan – compliance', 'مخطط الشراءات – المطابقة'],
  // chat
  "Écrivez à Afif… (Entrée pour envoyer)": ['Write to Afif… (Enter to send)', 'اكتب إلى عفيف… (Enter للإرسال)'],
  'Message à Afif': ['Message to Afif', 'رسالة إلى عفيف'],
  Envoyer: ['Send', 'إرسال'],
  Appliquer: ['Apply', 'تطبيق'],
  Ignorer: ['Ignore', 'تجاهل'],
  Ignorée: ['Ignored', 'تم التجاهل'],
  'Appliquée ✓': ['Applied ✓', 'طُبّق ✓'],
  'Réponse écrite sans IA (modèle indisponible)': ['Answer written without AI (model unavailable)', 'إجابة مكتوبة دون ذكاء اصطناعي (النموذج غير متاح)'],
  'Afif est réservé aux agents et aux administrateurs.': ['Afif is for agents and administrators.', 'عفيف مخصّص للأعوان والمشرفين.'],
  "Afif est indisponible pour le moment (service arrêté). L'ERP reste utilisable normalement.":
    ['Afif is unavailable right now (service stopped). The ERP still works normally.', 'عفيف غير متاح حاليًا (الخدمة متوقفة). يبقى النظام قابلًا للاستعمال بشكل عادي.'],
  'Afif indisponible': ['Afif unavailable', 'عفيف غير متاح'],
  // undo toast
  Annuler: ['Undo', 'تراجع'],
  'Action annulée': ['Action cancelled', 'أُلغي الإجراء'],
  'Déclaration appliquée au data pool': ['Declaration applied to the data pool', 'طُبّق التصريح على مستودع البيانات'],
  'Alerte confirmée et envoyée': ['Alert confirmed and sent', 'أُكّد التنبيه وأُرسل'],
  'Alerte écartée': ['Alert dismissed', 'استُبعد التنبيه'],
  'Tâche marquée terminée': ['Task marked done', 'عُلّمت المهمة كمنجزة'],
  'Agent restauré': ['Agent restored', 'استُرجع العون'],
  'Agent retiré': ['Agent removed', 'سُحب العون'],
  'Marché attribué': ['Contract awarded', 'أُسندت الصفقة'],
  'Candidature ajoutée': ['Candidature added', 'أُضيف الترشح'],
  'Projet créé': ['Project created', 'أُنشئ المشروع'],
  'Mise à jour enregistrée': ['Update recorded', 'سُجّل التحيين'],
  'Déclaration envoyée au super admin': ['Declaration sent to the super admin', 'أُرسل التصريح إلى المشرف العام'],
  'Tâche assignée': ['Task assigned', 'أُسندت المهمة'],
  'Agent ajouté': ['Agent added', 'أُضيف العون'],
  "Appel d'offres créé": ['Call for tenders created', 'أُنشئ طلب العروض'],
  // dashboards: common
  'AFI · AFIF': ['AFI · AFIF', 'AFI · AFIF'],
  'Rapport PDF': ['PDF report', 'تقرير PDF'],
  'Export CSV': ['CSV export', 'تصدير CSV'],
  'Vue d\'ensemble des marchés suivis : avancement, échéances et décisions qui attendent la Direction Générale.':
    ['Overview of the contracts followed: progress, deadlines and the decisions waiting for the Director General.', 'نظرة عامة على الصفقات المتابَعة: التقدم والآجال والقرارات التي تنتظر الإدارة العامة.'],
  'Marchés suivis': ['Contracts followed', 'الصفقات المتابَعة'],
  'M DT': ['M TND', 'م.د'],
  'k DT': ['k TND', 'أ.د'],
  DT: ['TND', 'د.ت'],
  Montant: ['Amount', 'المبلغ'],
  'Marchés en retard': ['Contracts late', 'الصفقات المتأخرة'],
  'Décisions attendues': ['Pending decisions', 'القرارات المنتظرة'],
  'Avancement par marché': ['Progress by contract', 'التقدم حسب الصفقة'],
  Physique: ['Physical', 'مادي'],
  Financier: ['Financial', 'مالي'],
  'Aucun marché en exécution.': ['No contract in progress.', 'لا توجد صفقة قيد التنفيذ.'],
  'Échéances proches': ['Upcoming deadlines', 'الآجال القريبة'],
  Valider: ['Validate', 'مصادقة'],
  "Valider ouvre l'appel d'offres : le score est calculé par l'ERP, l'attributaire est choisi par vous.":
    ['Validate opens the call for tenders: the ERP computes the score, you pick the winner.', 'المصادقة تفتح طلب العروض: النظام يحسب النتيجة وأنت تختار الفائز.'],
  "Ouvrir l'appel d'offres pour choisir l'attributaire": ['Open the call for tenders to pick the winner', 'فتح طلب العروض لاختيار الفائز'],
  'Aucune décision en attente.': ['No decision pending.', 'لا توجد قرارات معلّقة.'],
  'Tous les marchés': ['All contracts', 'كل الصفقات'],
  Objet: ['Subject', 'الموضوع'],
  Phase: ['Phase', 'المرحلة'],
  'Montant (M DT)': ['Amount (M TND)', 'المبلغ (م.د)'],
  'Avancement physique / financier': ['Physical / financial progress', 'التقدم المادي / المالي'],
  Échéance: ['Deadline', 'الأجل'],
  Statut: ['Status', 'الحالة'],
  Exécution: ['Execution', 'التنفيذ'],
  Réception: ['Acceptance', 'الاستلام'],
  Passation: ['Tendering', 'الإبرام'],
  Retard: ['Late', 'متأخر'],
  'Dans les délais': ['On time', 'في الآجال'],
  'À surveiller': ['To watch', 'للمراقبة'],
  Réceptionné: ['Accepted', 'مستلَم'],
  'En passation': ['Tendering', 'قيد الإبرام'],
  'Fin prévue': ['Planned end', 'النهاية المبرمجة'],
  'Fin projetée': ['Projected end', 'النهاية المتوقعة'],
  // finances
  'Montants engagés et payés par marché, écart entre avancement financier et physique, pénalités de retard estimées.':
    ['Committed and paid amounts per contract, gap between financial and physical progress, estimated late penalties.', 'المبالغ الملتزم بها والمدفوعة حسب الصفقة، والفارق بين التقدم المالي والمادي، وخطايا التأخير التقديرية.'],
  Engagé: ['Committed', 'الملتزم به'],
  Payé: ['Paid', 'المدفوع'],
  'Reste à payer': ['Left to pay', 'المتبقي للدفع'],
  'Pénalités estimées': ['Estimated penalties', 'الخطايا التقديرية'],
  'Payé par rapport au montant engagé': ['Paid against the committed amount', 'المدفوع مقارنة بالمبلغ الملتزم به'],
  'Détail par marché': ['Detail by contract', 'التفاصيل حسب الصفقة'],
  'Engagé (DT)': ['Committed (TND)', 'الملتزم به (د.ت)'],
  'Payé (DT)': ['Paid (TND)', 'المدفوع (د.ت)'],
  'Reste (DT)': ['Left (TND)', 'المتبقي (د.ت)'],
  'Écart financier − physique': ['Financial − physical gap', 'الفارق المالي − المادي'],
  'Pénalités estimées (DT)': ['Estimated penalties (TND)', 'الخطايا التقديرية (د.ت)'],
  'Payé = coût déclaré au dernier checkpoint. Pénalité estimée sur le retard projeté, au taux 1/1000 par jour (exemple de la règle), plafonnée à 5 % ; le taux réel est fixé par chaque marché. Règle :':
    ['Paid = cost declared at the last checkpoint. Penalty estimated on the projected delay, at 1/1000 per day (the rule\'s example), capped at 5 %; each contract sets its real rate. Rule:',
      'المدفوع = الكلفة المصرّح بها عند آخر نقطة مراقبة. الخطية مقدّرة على التأخير المتوقع بنسبة 1/1000 يوميًا (مثال القاعدة) وبسقف 5 %؛ تحدد كل صفقة نسبتها الفعلية. القاعدة:'],
  '(Pénalité = taux × montant HTVA × jours, plafond 5 % du montant définitif HTVA).':
    ['(Penalty = rate × amount excl. VAT × days, capped at 5 % of the final amount excl. VAT).', '(الخطية = النسبة × المبلغ دون أداء × الأيام، بسقف 5 % من المبلغ النهائي دون أداء).'],
  // planning
  'Retards projetés et prochaines échéances de chaque marché et projet.': ['Projected delays and next deadlines of each contract and project.', 'التأخيرات المتوقعة والآجال القادمة لكل صفقة ومشروع.'],
  jours: ['days', 'أيام'],
  j: ['d', 'ي'],
  'Retard moyen': ['Average delay', 'معدل التأخير'],
  'Échéances sous 14 jours': ['Deadlines within 14 days', 'آجال خلال 14 يومًا'],
  'Prochaine échéance': ['Next deadline', 'الأجل القادم'],
  'Retard cumulé par marché': ['Cumulated delay by contract', 'التأخير المتراكم حسب الصفقة'],
  'Aucun retard projeté.': ['No projected delay.', 'لا يوجد تأخير متوقع.'],
  Échéances: ['Deadlines', 'الآجال'],
  'Retard = fin projetée au rythme actuel − fin prévue. Échéance = prochain checkpoint sans mise à jour, sinon la fin prévue.':
    ['Delay = projected end at the current pace − planned end. Deadline = next checkpoint without an update, otherwise the planned end.', 'التأخير = النهاية المتوقعة بالنسق الحالي − النهاية المبرمجة. الأجل = نقطة المراقبة القادمة دون تحيين، وإلا فالنهاية المبرمجة.'],
  // risks
  'Registre des risques calculé par règles fixes, matrice probabilité × impact et recommandations pour la Direction Générale.':
    ['Risk register computed with fixed rules, probability × impact matrix and recommendations for the Director General.', 'سجل المخاطر محسوب بقواعد ثابتة، مع مصفوفة الاحتمال × الأثر وتوصيات للإدارة العامة.'],
  'Registre des risques': ['Risk register', 'سجل المخاطر'],
  'Aucun risque détecté.': ['No risk detected.', 'لم يُرصد أي خطر.'],
  Contractuelle: ['Contractual', 'تعاقدي'],
  Planification_: ['Planning', 'التخطيط'],
  Suivi: ['Follow-up', 'المتابعة'],
  Procédurale: ['Procedural', 'إجرائي'],
  Juridique: ['Legal', 'قانوني'],
  Financière: ['Financial', 'مالي'],
  Technique: ['Technical', 'تقني'],
  Qualité: ['Quality', 'الجودة'],
  'Score = probabilité (1–3) × impact (1–3). Barèmes fixes : retard (indice de périmètre, jours de retard), paiements (écart financier − physique), checkpoint dépassé, qualité sous 70, concurrence < 2 candidatures.':
    ['Score = probability (1–3) × impact (1–3). Fixed scales: delay (scope index, days late), payments (financial − physical gap), overdue checkpoint, quality below 70, competition < 2 candidatures.',
      'النتيجة = الاحتمال (1–3) × الأثر (1–3). سلالم ثابتة: التأخير (مؤشر الإنجاز، أيام التأخير)، الدفوعات (الفارق المالي − المادي)، نقطة مراقبة متجاوزة، جودة أقل من 70، منافسة بأقل من ترشحين.'],
  'Matrice probabilité × impact': ['Probability × impact matrix', 'مصفوفة الاحتمال × الأثر'],
  'Impact →': ['Impact →', 'الأثر ←'],
  'Probabilité →': ['Probability →', 'الاحتمال ←'],
  Faible: ['Low', 'ضعيف'],
  Forte: ['High', 'قوي'],
  'Recommandations pour la Direction Générale': ['Recommendations for the Director General', 'توصيات للإدارة العامة'],
  'Rien à signaler.': ['Nothing to report.', 'لا شيء يُذكر.'],
  'Propositions issues de règles fixes ; la décision revient à la Direction Générale.': ['Proposals from fixed rules; the decision belongs to the Director General.', 'مقترحات ناتجة عن قواعد ثابتة؛ القرار للإدارة العامة.'],
  'Simulation de prorogation': ['Extension simulation', 'محاكاة التمديد'],
  Marché: ['Contract', 'الصفقة'],
  'Prorogation accordée :': ['Extension granted:', 'التمديد الممنوح:'],
  'Retard résiduel': ['Remaining delay', 'التأخير المتبقي'],
  'Pénalité estimée': ['Estimated penalty', 'الخطية التقديرية'],
  "). L'octroi relève de la personne habilitée.": ['). Granting it is up to the authorised person.', '). المنح من صلاحية الشخص المؤهل.'],
  'Aucun marché en retard à simuler.': ['No late contract to simulate.', 'لا توجد صفقة متأخرة للمحاكاة.'],
  // compliance
  "Vérification ligne à ligne du plan annuel 2026 : procédure déclarée contre procédure requise par les seuils de l'art. 50, et délais J0 → J120.":
    ['Line-by-line check of the 2026 annual plan: declared procedure against the procedure required by the art. 50 thresholds, and J0 → J120 deadlines.', 'تثبت سطرًا بسطر من المخطط السنوي 2026: الإجراء المصرّح به مقابل الإجراء المطلوب حسب عتبات الفصل 50، وآجال J0 ← J120.'],
  'Lignes vérifiées': ['Lines checked', 'الأسطر المتثبَّت منها'],
  Conformes: ['Compliant', 'مطابقة'],
  'Non conformes': ['Non-compliant', 'غير مطابقة'],
  'À vérifier': ['To check', 'للتثبت'],
  'Notification après J120': ['Notification after J120', 'الإعلام بعد J120'],
  'Vérification ligne à ligne': ['Line-by-line check', 'التثبت سطرًا بسطر'],
  'Montant (DT)': ['Amount (TND)', 'المبلغ (د.ت)'],
  'Procédure déclarée': ['Declared procedure', 'الإجراء المصرّح به'],
  'Procédure requise': ['Required procedure', 'الإجراء المطلوب'],
  Conformité: ['Compliance', 'المطابقة'],
  Conforme: ['Compliant', 'مطابق'],
  'Non conforme': ['Non-compliant', 'غير مطابق'],
  'J0 / notification / J120': ['J0 / notification / J120', 'J0 / الإعلام / J120'],
  'Le plan ne précise pas HT ou TTC': ['The plan does not say excl. or incl. tax', 'لا يحدد المخطط إن كان المبلغ دون أداء أو بكل الأداءات'],
  'HT/TTC ?': ['excl./incl. tax?', 'دون أداء / بالأداءات؟'],
  "Appel d'offres": ['Call for tenders', 'طلب عروض'],
  'Procédure simplifiée': ['Simplified procedure', 'إجراء مبسّط'],
  Consultation: ['Consultation', 'استشارة'],
  'Consultation (sous le seuil)': ['Consultation (below the threshold)', 'استشارة (دون العتبة)'],
  'À déterminer': ['To be determined', 'يُحدَّد لاحقًا'],
  'catégorie non reconnue': ['category not recognised', 'صنف غير معروف'],
  "Procédure requise : seuils de l'art. 50 par catégorie (montant > plafond : appel d'offres ; dans la fourchette : procédure simplifiée). Catégorie déduite de l'objet ; à confirmer par le juriste. J0 = ouverture prévue + 1 jour ; J120 = J0 + 120 jours (validité des offres).":
    ['Required procedure: art. 50 thresholds by category (amount > ceiling: call for tenders; within the range: simplified procedure). Category inferred from the subject; to be confirmed by the lawyer. J0 = planned opening + 1 day; J120 = J0 + 120 days (bid validity).',
      'الإجراء المطلوب: عتبات الفصل 50 حسب الصنف (مبلغ أعلى من السقف: طلب عروض؛ ضمن المجال: إجراء مبسّط). الصنف مستنتج من الموضوع؛ يؤكده القانوني. J0 = الفتح المبرمج + يوم؛ J120 = J0 + 120 يومًا (صلوحية العروض).'],
  'Seuils (art. 50)': ['Thresholds (art. 50)', 'العتبات (الفصل 50)'],
  Catégorie: ['Category', 'الصنف'],
  'Au-delà': ['Above', 'ما فوق'],
  'Informatique / TIC': ['IT / ICT', 'الإعلامية / تكنولوجيا المعلومات'],
  'Études autres secteurs': ['Studies, other sectors', 'الدراسات، قطاعات أخرى'],
  'Fournitures autres secteurs': ['Supplies, other sectors', 'التزويد، قطاعات أخرى'],
  Travaux: ['Works', 'الأشغال'],
  'Délais (J0 + n jours)': ['Deadlines (J0 + n days)', 'الآجال (J0 + n يوم)'],
  '· ouverture des plis + 1 jour': ['· bid opening + 1 day', '· فتح العروض + يوم'],
  '· jalons de validité des offres': ['· bid validity milestones', '· مراحل صلوحية العروض'],
  'Notification attendue au plus tard à J120': ['Notification expected by J120 at the latest', 'الإعلام منتظر في أجل أقصاه J120'],
  'Constatation fournitures ≤ 15 jours': ['Supplies acceptance ≤ 15 days', 'معاينة التزويد ≤ 15 يومًا'],
  'Constatation travaux ≤ 8 jours': ['Works acceptance ≤ 8 days', 'معاينة الأشغال ≤ 8 أيام'],
  'Notifier les motifs de blocage ≤ 15 jours': ['Notify the reasons for blocking ≤ 15 days', 'الإعلام بأسباب التعطيل ≤ 15 يومًا'],
  'Mandatement ≤ 30 jours (45 cas particulier)': ['Payment order ≤ 30 days (45 special case)', 'الإذن بالدفع ≤ 30 يومًا (45 حالة خاصة)'],
  'Paiement ≤ 15 jours': ['Payment ≤ 15 days', 'الخلاص ≤ 15 يومًا'],
  'Examen du règlement définitif ≤ 20 jours': ['Review of the final settlement ≤ 20 days', 'دراسة الختم النهائي ≤ 20 يومًا'],
  'Règlement définitif soumis ≤ 90 jours': ['Final settlement submitted ≤ 90 days', 'تقديم الختم النهائي ≤ 90 يومًا'],
  "Inviter la commission d'achats ≥ 3 jours ouvrables avant l'ouverture": ['Invite the purchasing committee ≥ 3 working days before opening', 'دعوة لجنة الشراءات ≥ 3 أيام عمل قبل الفتح'],
  "Convoquer la commission d'ouverture ≥ 3 jours avant": ['Convene the opening committee ≥ 3 days before', 'دعوة لجنة الفتح ≥ 3 أيام قبل'],
  'Avis de la commission de contrôle ≤ 20 jours': ['Control committee opinion ≤ 20 days', 'رأي لجنة المراقبة ≤ 20 يومًا'],
  'J0 = ouverture + 1 ; J60/J90/J120 ; alerte J120 − 45': ['J0 = opening + 1; J60/J90/J120; alert at J120 − 45', 'J0 = الفتح + 1؛ J60/J90/J120؛ تنبيه عند J120 − 45'],
  'Évaluation ≤ 15 jours calendaires (tableau AFI)': ['Evaluation ≤ 15 calendar days (AFI table)', 'التقييم ≤ 15 يومًا (جدول الوكالة)'],
  'Calcul des pénalités (règle fixe, non-IA)': ['Penalty calculation (fixed rule, no AI)', 'احتساب الخطايا (قاعدة ثابتة، دون ذكاء اصطناعي)'],
  'Montant du marché (DT)': ['Contract amount (TND)', 'مبلغ الصفقة (د.ت)'],
  'Jours de retard': ['Days late', 'أيام التأخير'],
  'Taux journalier': ['Daily rate', 'النسبة اليومية'],
  'Pénalité brute (montant × taux × jours)': ['Gross penalty (amount × rate × days)', 'الخطية الخام (المبلغ × النسبة × الأيام)'],
  'Plafond 5 % du montant': ['Cap 5 % of the amount', 'السقف 5 % من المبلغ'],
  'Pénalité applicable': ['Applicable penalty', 'الخطية المنطبقة'],
  Règle: ['Rule', 'القاعدة'],
  'Points ouverts du plan': ['Open points of the plan', 'النقاط العالقة في المخطط'],
  'Coûts du plan 2026 : HT ou TTC ?': ['2026 plan costs: excl. or incl. tax?', 'كلفة مخطط 2026: دون أداء أم بالأداءات؟'],
  'Seuils art. 50 exprimés TTC · Plan prévisionnel 2026 : coût estimé en milliers de dinars sans préciser HT/TTC':
    ['Art. 50 thresholds are incl. tax · 2026 forecast plan: cost estimated in thousands of dinars without saying excl./incl. tax', 'عتبات الفصل 50 بكل الأداءات · المخطط التقديري 2026: الكلفة بآلاف الدنانير دون تحديد الأداءات'],
  'à trancher': ['to decide', 'للحسم'],
  // legal summaries shown as is in the data (French)
  'Pénalité = taux × montant HTVA × jours, plafond 5 % du montant définitif HTVA': ['Penalty = rate × amount excl. VAT × days, capped at 5 % of the final amount excl. VAT', 'الخطية = النسبة × المبلغ دون أداء × الأيام، بسقف 5 % من المبلغ النهائي دون أداء'],
  'Évaluation ≤ 15 jours ouvrables (cahier des charges [06], note DG)': ['Evaluation ≤ 15 working days (specification [06], DG note)', 'التقييم ≤ 15 يوم عمل (كراس الشروط [06]، مذكرة المدير العام)'],
  'Aide APII déduite du prix du terrain en zone de développement régional': ['APII aid deducted from the land price in a regional-development zone', 'منحة وكالة النهوض بالصناعة تُطرح من ثمن الأرض في منطقة التنمية الجهوية'],
  "Zone de développement régional : 4 mois après la lettre d'affectation": ['Regional-development zone: 4 months after the allocation letter', 'منطقة تنمية جهوية: 4 أشهر بعد رسالة التخصيص'],
};
delete F.Planification_;

// "Checkpoint 2" → "Point de contrôle 2"
const cp = (s) => s.replace(/\bCheckpoint (\d+)/g, (_, n) => L(`Point de contrôle ${n}`, `نقطة المراقبة ${n}`, `Checkpoint ${n}`));
const L = (fr, ar, en) => (LANG === 'ar' ? ar : LANG === 'en' ? en : fr);

// patterns for strings built with data inside; tested on the trimmed text, without a leading "· " or trailing " ✓"
const P = [
  [/^Project #(\d+)$/, (n) => L(`Projet n° ${n}`, `المشروع عدد ${n}`, `Project #${n}`)],
  [/^Appel d'offre #(\d+)$/, (n) => L(`Appel d'offres n° ${n}`, `طلب العروض عدد ${n}`, `Call for tenders #${n}`)],
  [/^Open project #(\d+)$/, (n) => L(`Ouvrir le projet n° ${n}`, `فتح المشروع عدد ${n}`, `Open project #${n}`)],
  [/^(Contractor|Investor): (.+) · zone (\S+)(?: · lot (\S+))? · agent (.+)$/, (k, who, z, lot, a) => L(
    `${k === 'Contractor' ? 'Titulaire' : 'Investisseur'} : ${who} · zone ${z}${lot ? ` · lot ${lot}` : ''} · agent ${a}`,
    `${k === 'Contractor' ? 'المقاول' : 'المستثمر'}: ${who} · المنطقة ${z}${lot ? ` · المقسم ${lot}` : ''} · العون ${a}`,
    `${k}: ${who} · zone ${z}${lot ? ` · lot ${lot}` : ''} · agent ${a}`)],
  [/^Quality at last checkpoint \((.+), (.+)\)$/, (c, d) => L(`Qualité au dernier point de contrôle (${cp(c)}, ${d})`, `الجودة عند آخر نقطة مراقبة (${cp(c)}، ${d})`, `Quality at last checkpoint (${c}, ${d})`)],
  [/^Checkpoint (\d+)$/, (n) => cp(`Checkpoint ${n}`)],
  [/^Checkpoint (\d+) · due (.+)$/, (n, d) => L(`Point de contrôle ${n} · échéance ${d}`, `نقطة المراقبة ${n} · الأجل ${d}`, `Checkpoint ${n} · due ${d}`)],
  [/^(\d+) alerts? to confirm$/, (n) => L(`${n} alerte(s) à confirmer`, `${n} تنبيه(ات) للتأكيد`, `${n} alert${n > 1 ? 's' : ''} to confirm`)],
  [/^#(\d+) · zone (\S+)(?: · plan (\S+))? · created by (.+) on (.+)$/, (n, z, pl, by, d) => L(
    `n° ${n} · zone ${z}${pl ? ` · plan ${pl}` : ''} · créé par ${by} le ${d}`, `عدد ${n} · المنطقة ${z}${pl ? ` · المخطط ${pl}` : ''} · أنشأه ${by} في ${d}`,
    `#${n} · zone ${z}${pl ? ` · plan ${pl}` : ''} · created by ${by} on ${d}`)],
  [/^Awarded by (.+) on (.+)\.$/, (by, d) => L(`Attribué par ${by} le ${d}.`, `أسنده ${by} في ${d}.`, `Awarded by ${by} on ${d}.`)],
  [/^(.+) \((\d+) projects?\)$/, (a, n) => L(`${a} (${n} projet(s))`, `${a} (${n} مشروع)`, `${a} (${n} project${n > 1 ? 's' : ''})`)],
  [/^(.+) · (\d+) open$/, (a, n) => L(`${a} · ${n} ouverte(s)`, `${a} · ${n} مفتوحة`, `${a} · ${n} open`)],
  [/^(.+) \((\w+)\) · (\d+) lots( · regional dev\.)?$/, (z, c, n, rd) => L(
    `${z} (${c}) · ${n} lot(s)${rd ? ' · dév. régional' : ''}`, `${z} (${c}) · ${n} مقسم${rd ? ' · تنمية جهوية' : ''}`, `${z} (${c}) · ${n} lot${n > 1 ? 's' : ''}${rd ? ' · regional dev.' : ''}`)],
  [/^(\d+) d$/, (n) => L(`${n} j`, `${n} يوم`, `${n} d`)],
  [/^(\d+) days$/, (n) => L(`${n} jours`, `${n} يوم`, `${n} days`)],
  [/^Annual plan 2026 · appels d'offres \((\d+)\)$/, (n) => L(`Plan annuel 2026 · appels d'offres (${n})`, `المخطط السنوي 2026 · طلبات العروض (${n})`, `Annual plan 2026 · calls for tenders (${n})`)],
  [/^Annual plan 2026 · consultations \((\d+)\)$/, (n) => L(`Plan annuel 2026 · consultations (${n})`, `المخطط السنوي 2026 · الاستشارات (${n})`, `Annual plan 2026 · consultations (${n})`)],
  [/^Tender tracker \((\d+)\)$/, (n) => L(`Suivi des appels d'offres (${n})`, `متابعة طلبات العروض (${n})`, `Tender tracker (${n})`)],
  [/^([\d\s  ,.−-]+) TND$/, (n) => L(`${n} DT`, `${n} د.ت`, `${n} TND`)],
  [/^([\d\s  ,.−-]+) kDT$/, (n) => L(`${n} kDT`, `${n} أ.د`, `${n} k TND`)],
  [/^(Informatique \/ TIC|Études autres secteurs|Fournitures autres secteurs|Travaux) (.+) DT TTC$/, (c, r) => L(null, `${F[c][1]} ${r} د.ت بكل الأداءات`, `${F[c][0]} ${r} TND incl. tax`)],
  [/^art\. dépouillement$/, () => L(null, 'الفصل: فرز العروض', 'art. bid evaluation')],
  [/^Sources \((\d+)\)$/, (n) => L(`Sources (${n})`, `المصادر (${n})`, `Sources (${n})`)],
  [/^Source: data pool ·$/, () => L('Source : data pool ·', 'المصدر: مستودع البيانات ·', 'Source: data pool ·')],
  [/^Source: data pool$/, () => L('Source : data pool', 'المصدر: مستودع البيانات', 'Source: data pool')],
  [/^refreshed (.+)$/, (d) => L(`actualisé le ${d}`, `حُدّث في ${d}`, `refreshed ${d}`)],
  [/^(\S+): last refresh (.+)$/, (s, d) => L(`${s} : actualisé le ${d}`, `${s}: آخر تحديث ${d}`, `${s}: last refresh ${d}`)],
  [/^Pick (.+)$/, (x) => L(`Choisir ${x}`, `اختيار ${x}`, `Pick ${x}`)],
  [/^task (\d+) · (opportunity|follow-up)$/, (n, k) => L(`tâche ${n} · ${k === 'opportunity' ? 'opportunité' : 'suivi'}`, `المهمة ${n} · ${k === 'opportunity' ? 'فرصة' : 'متابعة'}`, `task ${n} · ${k}`)],
  [/^applied (.+)$/, (d) => L(`appliquée le ${d}`, `طُبّق في ${d}`, `applied ${d}`)],
  [/^sent to (.+)$/, (x) => L(`envoyée à ${x}`, `أُرسل إلى ${x}`, `sent to ${x}`)],
  [/^Généré le (.+) · (.+)$/, (d, w) => L(`Généré le ${d} · ${w}`, `أُنشئ في ${d} · ${w}`, `Generated on ${d} · ${w}`)],
  [/^(\d+) candidature\(s\) · meilleur score : (.+)$/, (n, b) => L(`${n} candidature(s) · meilleur score : ${b}`, `${n} ترشح · أفضل نتيجة: ${b}`, `${n} candidature(s) · best score: ${b}`)],
  [/^(\d+) candidature\(s\)$/, (n) => L(`${n} candidature(s)`, `${n} ترشح`, `${n} candidature(s)`)],
  [/^Attribution (\S+)$/, (r) => L(`Attribution ${r}`, `إسناد ${r}`, `Award ${r}`)],
  [/^Physique (\S+) % · Financier (\S+) %$/, (a, b) => L(`Physique ${a} % · Financier ${b} %`, `مادي ${a} % · مالي ${b} %`, `Physical ${a} % · Financial ${b} %`)],
  [/^Retard projeté de (\d+) j sur (\S+)$/, (n, r) => L(`Retard projeté de ${n} j sur ${r}`, `تأخير متوقع بـ ${n} يوم في ${r}`, `Projected delay of ${n} d on ${r}`)],
  [/^Paiements en avance sur l'avancement physique \((\S+)\)$/, (r) => L(`Paiements en avance sur l'avancement physique (${r})`, `دفوعات تسبق التقدم المادي (${r})`, `Payments ahead of physical progress (${r})`)],
  [/^Checkpoint dépassé sans mise à jour \((\S+)\)$/, (r) => L(`Point de contrôle dépassé sans mise à jour (${r})`, `نقطة مراقبة متجاوزة دون تحيين (${r})`, `Checkpoint overdue without an update (${r})`)],
  [/^Qualité (\S+)\/100 sous le seuil \((\S+)\)$/, (q, r) => L(`Qualité ${q}/100 sous le seuil (${r})`, `الجودة ${q}/100 دون العتبة (${r})`, `Quality ${q}/100 below the threshold (${r})`)],
  [/^Concurrence faible : (\d+) candidature sur (\S+)$/, (n, r) => L(`Concurrence faible : ${n} candidature sur ${r}`, `منافسة ضعيفة: ${n} ترشح في ${r}`, `Weak competition: ${n} candidature on ${r}`)],
  [/^Examiner une prorogation ou l'application de pénalités sur (\S+) \((.+)\) : (\d+) jours de retard projeté(?:, environ (\d+) k DT de pénalités estimées)?\. Source : règle (\S+)\.$/,
    (r, p, n, k, rule) => L(null,
      `دراسة تمديد أو تطبيق خطايا على ${r} (${p}): ${n} يوم تأخير متوقع${k ? `، حوالي ${k} أ.د خطايا تقديرية` : ''}. المصدر: القاعدة ${rule}.`,
      `Consider an extension or late penalties on ${r} (${p}): ${n} days of projected delay${k ? `, about ${k} k TND of estimated penalties` : ''}. Source: rule ${rule}.`)],
  [/^Rééquilibrer les paiements de (\S+) : l'avancement financier \((\S+) %\) dépasse l'avancement physique \((\S+) %\)\.$/, (r, f, p) => L(null,
    `إعادة توازن دفوعات ${r}: التقدم المالي (${f} %) يتجاوز التقدم المادي (${p} %).`, `Rebalance the payments of ${r}: financial progress (${f} %) is ahead of physical progress (${p} %).`)],
  [/^Demander à (.+) les données du checkpoint en retard de (\S+) \(agent : (.+)\)\.$/, (who, r, a) => L(`Demander à ${who} les données du point de contrôle en retard de ${r} (agent : ${a}).`,
    `طلب بيانات نقطة المراقبة المتأخرة لـ ${r} من ${who} (العون: ${a}).`, `Ask ${who} for the overdue checkpoint data of ${r} (agent: ${a}).`)],
  [/^Analyser les causes de la baisse de qualité sur (\S+) avec l'agent (.+)\.$/, (r, a) => L(null, `تحليل أسباب تراجع الجودة في ${r} مع العون ${a}.`, `Analyse why quality dropped on ${r} with agent ${a}.`)],
  [/^Vérifier la publicité de (\S+) avant de choisir l'attributaire : une seule candidature reçue\.$/, (r) => L(null,
    `التثبت من إشهار ${r} قبل اختيار الفائز: ورد ترشح واحد فقط.`, `Check how ${r} was advertised before picking the winner: only one candidature received.`)],
  [/^(\d+) j de retard$/, (n) => L(`${n} j de retard`, `${n} يوم تأخير`, `${n} d late`)],
  [/^(\S+) · (\d+) j de retard$/, (r, n) => L(`${r} · ${n} j de retard`, `${r} · ${n} يوم تأخير`, `${r} · ${n} d late`)],
  [/^(\d+) jours$/, (n) => L(`${n} jours`, `${n} يوم`, `${n} days`)],
  [/^(\d+) dépassée\(s\)$/, (n) => L(`${n} dépassée(s)`, `${n} متجاوزة`, `${n} overdue`)],
  [/^Fin prévue (.+) · fin projetée (.+)$/, (a, b) => L(`Fin prévue ${a} · fin projetée ${b}`, `النهاية المبرمجة ${a} · النهاية المتوقعة ${b}`, `Planned end ${a} · projected end ${b}`)],
  [/^Taux (\S+) par jour, plafond (\S+) % du montant \(règle$/, (r, c) => L(null, `النسبة ${r} يوميًا، بسقف ${c} % من المبلغ (القاعدة`, `Rate ${r} per day, cap ${c} % of the amount (rule`)],
  [/^Plafond (\S+) % du montant$/, (c) => L(null, `السقف ${c} % من المبلغ`, `Cap ${c} % of the amount`)],
  [/^Pénalité applicable \(plafonnée à (\S+) %\)$/, (c) => L(null, `الخطية المنطبقة (بسقف ${c} %)`, `Applicable penalty (capped at ${c} %)`)],
  [/^: Pénalité = taux × montant HTVA × jours, plafond 5 % du montant définitif HTVA · art\. (\S+)\. Le taux réel est fixé par le cahier des charges de chaque marché\.$/, (a) => L(null,
    `: الخطية = النسبة × المبلغ دون أداء × الأيام، بسقف 5 % من المبلغ النهائي دون أداء · الفصل ${a}. تحدد كراس شروط كل صفقة النسبة الفعلية.`,
    `: Penalty = rate × amount excl. VAT × days, capped at 5 % of the final amount excl. VAT · art. ${a}. Each contract's specification sets the real rate.`)],
  [/^(.*) art\. 50\. Seuils à confirmer par le juriste\.$/, (d) => L(null, `${d} الفصل 50. العتبات يؤكدها القانوني.`, `${d} art. 50. Thresholds to be confirmed by the lawyer.`)],
  [/^Sources : (.+?)\. Statut : Retard = fin projetée après la fin prévue ; À surveiller = qualité < 85, checkpoint dépassé ou écart financier − physique > 10 pts\.$/, (s) => L(null,
    `المصادر: ${s}. الحالة: متأخر = النهاية المتوقعة بعد النهاية المبرمجة؛ للمراقبة = جودة < 85، أو نقطة مراقبة متجاوزة، أو فارق مالي − مادي > 10 نقاط.`,
    `Sources: ${s}. Status: Late = projected end after the planned end; To watch = quality < 85, overdue checkpoint or financial − physical gap > 10 pts.`)],
  [/^Sources : (.+)$/, (s) => L(null, `المصادر: ${s}`, `Sources: ${s}`)],
  [/^([+-]?\d+) pts$/, (n) => L(null, `${n} نقاط`, `${n} pts`)],
  [/^(\d+) \/ (\d+)$/, () => null],
  [/^art\. (\S+) ·$/, (a) => L(null, `الفصل ${a} ·`, `art. ${a} ·`)],
  [/^· art\. (\S+)$/, (a) => L(null, `· الفصل ${a}`, `· art. ${a}`)],
  [/^(\d+) j$/, (n) => L(null, `${n} يوم`, `${n} d`)],
  [/^Agent (\d+)$/, (n) => L(null, `العون ${n}`, `Agent ${n}`)],
  [/^Admin \(DG\) (\d+)$/, (n) => L(null, `المشرف (المدير العام) ${n}`, `Admin (DG) ${n}`)],
  [/^Super admin \(PDG\) (\d+)$/, (n) => L(null, `المشرف العام (الرئيس المدير العام) ${n}`, `Super admin (CEO) ${n}`)],
  // DB alert message (written in English by the ERP)
  [/^Checkpoint (\d+): quality (\S+)\/100 \(scope (\S+), cost (\S+), duration (\S+)\)\.(.*)$/, (n, q, s, c, d, rest) => {
    let out = L(`Point de contrôle ${n} : qualité ${q}/100 (périmètre ${s}, coût ${c}, durée ${d}).`, `نقطة المراقبة ${n}: الجودة ${q}/100 (الإنجاز ${s}، الكلفة ${c}، المدة ${d}).`,
      `Checkpoint ${n}: quality ${q}/100 (scope ${s}, cost ${c}, duration ${d}).`);
    const m = rest.match(/At this pace the project ends on (\S+), (\d+) days after the planned end \((\S+)\)\./);
    if (m) out += ' ' + L(`À ce rythme, le projet finit le ${m[1]}, ${m[2]} jours après la fin prévue (${m[3]}).`, `بهذا النسق ينتهي المشروع في ${m[1]}، أي ${m[2]} يومًا بعد النهاية المبرمجة (${m[3]}).`,
      `At this pace the project ends on ${m[1]}, ${m[2]} days after the planned end (${m[3]}).`);
    if (/No progress reported/.test(rest)) out += ' ' + L("Aucun avancement déclaré : la date de fin ne peut pas être projetée.", 'لم يُصرَّح بأي تقدم: لا يمكن توقع تاريخ النهاية.', 'No progress reported: the end date cannot be projected.');
    if (/Deadline danger/.test(rest)) out += ' ' + L("Échéance en danger : merci d'agir pour rattraper le retard.", 'خطر على الأجل: الرجاء التدخل لتدارك التأخير.', 'Deadline danger: please act to catch up.');
    return out;
  }],
  [/^Quality (\S+)\/100: deadline danger\. The ERP proposed an alert, confirm or dismiss it\.$/, (q) => L(`Qualité ${q}/100 : échéance en danger. L'ERP a proposé une alerte, confirmez-la ou écartez-la.`,
    `الجودة ${q}/100: خطر على الأجل. اقترح النظام تنبيهًا، أكّده أو استبعده.`, `Quality ${q}/100: deadline danger. The ERP proposed an alert, confirm or dismiss it.`)],
  [/^Quality (\S+)\/100: on track\.$/, (q) => L(`Qualité ${q}/100 : dans les temps.`, `الجودة ${q}/100: في الآجال.`, `Quality ${q}/100: on track.`)],
  [/^Pipeline (\S+) lancé$/, (p) => L(null, `تم تشغيل المسار ${p}`, `Pipeline ${p} started`)],
  [/^Proposition d'Afif appliquée : (.+)$/, (x) => L(null, `طُبّق مقترح عفيف: ${t(x)}`, `Afif's proposal applied: ${t(x)}`)],
  // labels of Afif's proposal cards, written in French by the ERP (src/mcp.js)
  [/^(Envoyer|Écarter) l'alerte de « (.+) »$/, (a, x) => L(null, `${a === 'Envoyer' ? 'إرسال' : 'استبعاد'} تنبيه « ${x} »`, `${a === 'Envoyer' ? 'Send' : 'Dismiss'} the alert on « ${x} »`)],
  [/^Mise à jour « (.+) », (.+) : avancement (\S+) %, coût (\S+) TND$/, (x, c, a, k) => L(null,
    `تحيين « ${x} »، ${cp(c)}: الإنجاز ${a} %، الكلفة ${k} د.ت`, `Update « ${x} », ${c}: progress ${a} %, cost ${k} TND`)],
  [/^Déclaration « (terminé|non terminé) » pour « (.+) »$/, (st, x) => L(null,
    `تصريح « ${st === 'terminé' ? 'منتهٍ' : 'غير منتهٍ'} » لـ « ${x} »`, `Declaration « ${st === 'terminé' ? 'finished' : 'not finished'} » for « ${x} »`)],
  [/^Marquer la tâche « (.+) » comme faite$/, (x) => L(null, `تعليم المهمة « ${x} » كمنجزة`, `Mark the task « ${x} » as done`)],
  [/^ERP AFIF \(outil (\w+)\)$/, (o) => L(null, `نظام AFIF (الأداة ${o})`, `AFIF ERP (tool ${o})`)],
  [/^Only (.+) can do this$/, (r) => L(`Seul(s) ${r} peu(ven)t faire cela`, `هذا الإجراء مخصص لـ ${r}`, `Only ${r} can do this`)],
  [/^Pipeline service unreachable at (.+)$/, (x) => L(`Service des pipelines injoignable à ${x}`, `خدمة المسارات غير متاحة على ${x}`, `Pipeline service unreachable at ${x}`)],
];

// ERP data quoted inside Afif's answers (alert messages, checkpoint names are stored in English): display only
const ALERT_RE = /Checkpoint \d+: quality \S+\/100 \(scope \S+, cost \S+, duration \S+\)\.(?: At this pace the project ends on \S+, \d+ days after the planned end \(\S+\)\.| No progress reported: the end date cannot be projected\.)?(?: Deadline danger: please act to catch up\.)?/g;
export function tInline(line) {
  if (LANG === 'en') return line;
  return String(line).replace(ALERT_RE, (m) => t(m)).replace(/\bCheckpoint (\d+)\b/g, (m) => cp(m));
}

const norm = (s) => s.replace(/\s+/g, ' ').trim();
function core(s) {                                          // exact dictionary, then patterns
  if (E[s]) return LANG === 'en' ? s : E[s][LANG === 'ar' ? 1 : 0];
  if (F[s]) return LANG === 'fr' ? s : F[s][LANG === 'ar' ? 1 : 0];
  for (const [re, fn] of P) {
    const m = s.match(re);
    if (m) { const r = fn(...m.slice(1)); return r == null ? (LANG === 'fr' ? s : null) : r; }
  }
  return null;
}
// L(null, …) means "the source is already French": keep it in French
export function t(text) {
  const s = norm(String(text ?? ''));
  if (!s) return text;
  let r = core(s);
  if (r == null) {                                          // "· X", "X ✓", "X :" wrappers around a known string
    const m = s.match(/^(·\s*)?(.*?)(\s*✓|\s*:)?$/);
    if (m && (m[1] || m[3])) { const c = core(m[2]); if (c != null) r = `${m[1] || ''}${c}${m[3] || ''}`; }
  }
  if (r == null) return text;
  const lead = String(text).match(/^\s*/)[0], trail = String(text).match(/\s*$/)[0];
  return lead + r + trail;
}

// ---------- DOM: translate text nodes and attributes as they appear, remember the source to switch back ----------
const ORIG = new WeakMap(), DONE = new WeakMap(), ATTR = new WeakMap();
const ATTRS = ['placeholder', 'title', 'aria-label'];
const SKIP = '[data-i18n-skip], .bub .tx, .prop small, script, style, textarea, .mono';   // Afif's own words stay as written
const SKIP_ATTR = '[data-i18n-skip], .bub .tx, .prop small';
const skipped = (el, sel = SKIP) => !el || el.closest(sel);

function doText(n) {
  if (DONE.get(n) === n.data) return;                       // our own write
  if (skipped(n.parentElement)) return;
  ORIG.set(n, n.data);
  const r = t(n.data);
  if (r !== n.data) n.data = r;
  DONE.set(n, n.data);
}
function doAttrs(el) {
  if (skipped(el, SKIP_ATTR)) return;
  let o = ATTR.get(el);
  for (const a of ATTRS) {
    if (!el.hasAttribute(a)) continue;
    const v = el.getAttribute(a);
    if (!o) { o = {}; ATTR.set(el, o); }
    if (o[a] && o[a].done === v) continue;
    o[a] = { src: v };
    const r = t(v);
    if (r !== v) el.setAttribute(a, r);
    o[a].done = r;
  }
}
function walk(root) {
  if (root.nodeType === 3) { doText(root); return; }
  if (root.nodeType !== 1) return;
  doAttrs(root);
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
  for (let n = w.nextNode(); n; n = w.nextNode()) (n.nodeType === 3 ? doText(n) : doAttrs(n));
}
const obs = new MutationObserver((list) => {
  for (const m of list) {
    if (m.type === 'childList') m.addedNodes.forEach(walk);
    else if (m.type === 'characterData') doText(m.target);
    else if (m.type === 'attributes') doAttrs(m.target);
  }
});

export function applyLang() {
  document.documentElement.lang = LANG;
  document.documentElement.dir = LANG === 'ar' ? 'rtl' : 'ltr';
}
export function startI18n() {
  applyLang();
  walk(document.body);
  obs.observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });
}
export function setLang(l) {
  if (!LANGS[l] || l === LANG) return;
  LANG = l;
  localStorage.setItem('erp-lang', l);
  applyLang();
  // put every source text back, then translate again in the new language
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
  for (let n = w.nextNode(); n; n = w.nextNode()) {
    if (n.nodeType === 3) { if (ORIG.has(n) && DONE.get(n) === n.data) { n.data = ORIG.get(n); DONE.delete(n); } }
    else { const o = ATTR.get(n); if (o) for (const a in o) if (n.getAttribute(a) === o[a].done) { n.setAttribute(a, o[a].src); o[a].done = null; } }
  }
  obs.takeRecords();
  walk(document.body);
  obs.takeRecords();
}
