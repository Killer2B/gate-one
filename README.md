# OneDrive Quickstart (Device Code) — scro78-my.sharepoint.com

مشروع بسيط للمبتدئين: يسجّل الدخول إلى حساب OneDrive for Business المرتبط بنطاقك (`scro78-my.sharepoint.com`) ويعرض أول قائمة ملفات من مجلد الجذر — بدون سيرفر، فقط على جهازك.

## المتطلبات
- حسابك في Microsoft 365 (العمل/المدرسة).
- اشتراك المطوّر + OneDrive for Business (5 تيرا).
- Python 3.9+ على جهازك.

## الخطوة 1 — إنشاء تطبيق في Azure AD
1. ادخل على **Azure Portal** > **Microsoft Entra ID** > **App registrations** > **New registration**.
2. الاسم: `OneDrive-Quickstart-DeviceCode` (أي اسم يناسبك).
3. **Supported account types**: اختر `Accounts in any organizational directory (Any Azure AD directory - Multitenant)` أو استخدم Tenantك فقط إذا تفضل.
4. لا تحتاج Redirect URI (لأننا نستخدم **Device Code Flow**).
5. بعد الإنشاء: من صفحة التطبيق انسخ **Application (client) ID** — سنضعه في `.env`.

### API permissions
- Microsoft Graph (Delegated):
  - `User.Read`
  - `Files.Read`
  - `offline_access`
> لا يلزم Admin consent في العادة لهذه الأذونات عند استخدامك حسابك الشخصي في التينانت.

### إعدادات إضافية
- **Allow public client flows**: فعِّل خيار `Allow public client flows` (للـ Device Code) من **Authentication** > **Advanced settings**.

## الخطوة 2 — التحضير محليًا
1. نزّل الملفات (`main.py`, `requirements.txt`, `.env.example`, `README.md`).
2. ثبّت المتطلبات:
   ```bash
   python -m pip install -r requirements.txt
   ```
3. انسخ `.env.example` إلى `.env` ثم عدّل القيم:
   ```env
   CLIENT_ID=ضع_هنا_المعرف
   TENANT_ID=organizations
   ```
   - إذا تعرف **Tenant ID** الخاص بك، استبدل `organizations` بـ رقم التينانت (أفضل).
   - نطاق `scro78-my.sharepoint.com` هو نطاق OneDrive/SharePoint الخاص بك، لكن لا تحتاج تضعه في الإعدادات — نقطة الوصول تتم عبر Microsoft Graph (`https://graph.microsoft.com/v1.0/me/drive/...`).

## الخطوة 3 — التشغيل
```bash
python main.py
```
- سيظهر لك كود وأمر لزيارة `https://microsoft.com/devicelogin` — أدخل الكود وسجّل الدخول بحسابك.
- سيعرض البرنامج أول (حتى 50) عنصرًا في جذر OneDrive لديك، ويحفظ ملف `one_drive_root_snapshot.json` للمعاينة.

## كيف أوسّع المشروع لاحقًا؟
- **تصفية مجلد معيّن**: بدّل نقطة النهاية إلى `.../me/drive/root:/اسم_المجلد:/children`
- **تنزيل ملف**: استخدم الحقل `@microsoft.graph.downloadUrl` من نتيجة Graph لتنزيل الملف مباشرة.
- **معالجة ملفات**: بعد التنزيل، نفّذ التحويل/التحليل الذي تريده محليًا.
- **التعامل مع الازدحام (throttling)**: الكود فيه Backoff تلقائي لحالات 429/503/504.

> تذكير: لست بحاجة لذكر `scro78-my.sharepoint.com` في الكود. Microsoft Graph يتكفّل بالتوجيه إلى مخزن OneDrive الصحيح لحسابك.

بالتوفيق! وإذا حابب نضيف مثال لتنزيل ملف أو العمل على مجلد معين، أخبرني.
