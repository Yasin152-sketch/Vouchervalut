<div align="center">

# 🛡️ VoucherVault — Atomic Digital Voucher Exchange

**High-concurrency digital gift voucher exchange engineered with PostgreSQL row-level locking, AES-256 Fernet encryption, deterministic idempotency, and dual-mode JWT/2FA authentication.**

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.x-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/Django_REST_Framework-API-A30000?style=for-the-badge&logo=django&logoColor=white)](https://www.django-rest-framework.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-Responsive_UI-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![Alpine.js](https://img.shields.io/badge/Alpine.js-3.14-8BC0D0?style=for-the-badge&logo=alpinedotjs&logoColor=black)](https://alpinejs.dev/)

</div>

---

## 📖 Overview

**VoucherVault** is a full-stack digital voucher marketplace built to solve real-world **fintech and flash-sale concurrency challenges**. During high-demand voucher drops, naive checkout systems suffer from race conditions, double-spending, and duplicate charges on network retries.

VoucherVault eliminates these failure modes by combining:

- **Pessimistic Row-Level Locking (`SELECT ... FOR UPDATE`)** inside atomic PostgreSQL transactions so two users can never claim the same voucher simultaneously.
- **Deterministic Idempotency (`X-Idempotency-Key`)** backed by an `IdempotencyLog` table so retried requests safely replay the original order response without double-debiting the wallet.
- **Zero-Knowledge At-Rest Storage** using `cryptography.fernet` (AES-256) so plaintext voucher codes never touch the database and are decrypted ephemerally only after settlement commits.
- **Dual Authentication & 2FA** supporting SimpleJWT password login, 6-digit Email OTP verification with SMTP + console fallback, and quick OAuth enrollment.
- **Mobile-First Responsive UI** featuring a live Exchange, Wallet Studio, Decrypted Vault, Simulated UPI QR Checkout, and an interactive API & JWT Diagnostics Lab.

---

## ✨ Key Features

- **Atomic Voucher Settlement:** Wraps voucher locking, wallet balance verification, debit, voucher state transition (`AVAILABLE` → `CLAIMED`), and order creation in a single `transaction.atomic()` block.
- **Bot & Abuse Protection:** Scoped DRF throttling (`CheckoutRateThrottle` — 3 checkouts/minute) with structured HTTP `429 Too Many Requests` countdown handling on the frontend.
- **Encrypted Secret Reveal:** Voucher codes are encrypted at rest via `vouchers/crypto_utils.py` and revealed with a matrix-scramble UI modal and one-click copy.
- **In-App Testnet Wallet:** Instant balance top-ups, automatic `Wallet` & `UserWallet` synchronization, and full order audit history.
- **Built-In API & JWT Lab:** Directly test `/api/v1/orders/health/`, rotate SimpleJWT access tokens, and inspect registered endpoints from the browser.

---

## 🏗️ Architecture & Checkout Flow

```mermaid
sequenceDiagram
    autonumber
    actor User as Client (Alpine.js UI)
    participant API as Django REST Framework
    participant Throttle as CheckoutRateThrottle (3/min)
    participant Idem as IdempotencyLog
    participant DB as PostgreSQL (Atomic TX)
    participant Crypto as Fernet AES-256

    User->>API: POST /api/v1/orders/checkout/<br/>(Bearer JWT + X-Idempotency-Key)
    API->>Throttle: Check rate limit
    alt Rate Limit Exceeded
        Throttle-->>User: 429 Too Many Requests (Retry-After)
    end
    API->>Idem: Lookup X-Idempotency-Key
    alt Key Already Exists
        Idem-->>User: Replay Cached Order Response (No Double-Debit)
    else New Request
        API->>DB: BEGIN transaction.atomic()
        API->>DB: SELECT voucher FOR UPDATE (status='AVAILABLE')
        API->>DB: SELECT wallet FOR UPDATE (user=request.user)
        alt Insufficient Balance / Out of Stock
            DB-->>User: 400 Bad Request / 409 Conflict (ROLLBACK)
        else Valid Settlement
            DB->>DB: Deduct Wallet & Mark Voucher CLAIMED
            API->>Crypto: Decrypt voucher.encrypted_code
            Crypto-->>API: Plaintext Voucher Key
            DB->>DB: Create Order & Save IdempotencyLog
            DB-->>API: COMMIT
            API-->>User: 201 Created + Revealed Voucher Code
        end
    end
```

---

## 🛠️ Tech Stack

| Layer                         | Technologies                                                                                                         |
| :---------------------------- | :------------------------------------------------------------------------------------------------------------------- |
| **Backend Framework**         | Python 3.11+, Django, Django REST Framework (DRF)                                                                    |
| **Database**                  | PostgreSQL (`select_for_update` row-level locking, atomic transactions)                                              |
| **Authentication & Security** | `djangorestframework-simplejwt` (JWT), Email 6-Digit OTP 2FA, `cryptography.fernet` (AES-256), Custom DRF Throttling |
| **Frontend**                  | HTML5, Tailwind CSS, Alpine.js 3.14, Lucide Icons, QRious (Dynamic UPI QR), Canvas Confetti                          |
| **Email & SMS Gateways**      | Django SMTP (Gmail) with Console Fallback, Fast2SMS API Integration                                                  |

---

## 📂 Project Structure

```text
vouchervalut/
├── core/
│   ├── settings.py          # Django, DRF, SimpleJWT, PostgreSQL & SMTP configuration
│   ├── urls.py              # Root URL routing (Frontend, Admin, API v1)
│   ├── exceptions.py        # Custom DRF exception handler
│   ├── asgi.py / wsgi.py    # Production server entrypoints
├── orders/
│   ├── models.py            # Order, Wallet, UserWallet, PhoneOTP, IdempotencyLog
│   ├── views.py             # OTP Auth, Social Enroll, Wallet, Orders & Atomic Checkout
│   ├── throttles.py         # CheckoutRateThrottle (HTTP 429 protection)
│   ├── serializers.py       # Order & Wallet serializers
│   ├── urls.py              # /api/v1/orders/ routes
│   └── admin.py             # Admin registrations
├── vouchers/
│   ├── models.py            # Voucher model (status, pricing, encrypted_code)
│   ├── crypto_utils.py      # AES-256 Fernet encryption & decryption utilities
│   ├── views.py             # VoucherListAPIView
│   ├── serializers.py       # Voucher serializers
│   └── urls.py              # /api/v1/vouchers/ routes
├── templates/
│   └── index.html           # Responsive SPA frontend (Exchange, Wallet, Vault, API Lab)
├── manage.py
├── requirements.txt
└── .gitignore
```

---

## 📡 API Endpoints

### Authentication (`/api/v1/auth/`)

| Method | Endpoint                          |  Auth  | Description                                                                            |
| :----- | :-------------------------------- | :----: | :------------------------------------------------------------------------------------- |
| `POST` | `/api/v1/auth/login/`             | Public | Standard username/password login (returns JWT `access` & `refresh`)                    |
| `POST` | `/api/v1/auth/refresh/`           | Public | Rotates JWT access token using refresh token                                           |
| `POST` | `/api/v1/auth/send-otp/`          | Public | Generates & dispatches 6-digit 2FA OTP via Email SMTP (with console fallback)          |
| `POST` | `/api/v1/auth/verify-otp/`        | Public | Verifies 6-digit OTP (5-min expiry), auto-provisions user & ₹5,000 wallet, returns JWT |
| `POST` | `/api/v1/auth/social/<provider>/` | Public | Quick OAuth demo enrollment (`google`, `github`)                                       |

### Vouchers, Wallet & Orders (`/api/v1/`)

| Method | Endpoint                    |  Auth  | Description                                                                     |
| :----- | :-------------------------- | :----: | :------------------------------------------------------------------------------ |
| `GET`  | `/api/v1/vouchers/`         | Public | Lists available encrypted vouchers with brand & discount metadata               |
| `POST` | `/api/v1/orders/checkout/`  |  JWT   | Atomic voucher purchase (`X-Idempotency-Key` supported, throttled at 3 req/min) |
| `GET`  | `/api/v1/orders/wallet/`    |  JWT   | Fetches authenticated user's current wallet balance                             |
| `POST` | `/api/v1/orders/wallet/`    |  JWT   | Credits virtual INR test funds into the user's wallet                           |
| `GET`  | `/api/v1/orders/my-orders/` |  JWT   | Returns order history with safely decrypted voucher codes                       |
| `GET`  | `/api/v1/orders/health/`    |  JWT   | Authenticated health probe verifying Bearer token & user context                |
| `GET`  | `/admin/`                   | Staff  | Django Admin panel for managing vouchers, orders, and wallets                   |

---

## ⚙️ Local Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yasin152-sketch/vouchervalut.git
cd vouchervalut
```

### 2. Create & Activate Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root (or update `core/settings.py` with your local credentials):

```env
SECRET_KEY=your-django-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

# PostgreSQL Database
DB_NAME=vouchervault_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=127.0.0.1
DB_PORT=5432

# Fernet Encryption Key (Generate via: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
FERNET_KEY=your-32-byte-base64-fernet-key

# Email SMTP (Optional — falls back to terminal console if not configured)
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-gmail-app-password
```

### 5. Run Migrations & Create Superuser

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 6. Start the Development Server

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser to access the **VoucherVault Exchange**, or `http://127.0.0.1:8000/admin/` to add encrypted vouchers.

---

## 🧪 Testing Concurrency & Rate Limiting

1. **Idempotency Replay:** Send two `POST /api/v1/orders/checkout/` requests with the same `X-Idempotency-Key` header — the second request returns the cached `201 Created` response without deducting additional balance.
2. **Rate Limit (HTTP 429):** Attempt more than **3 checkouts within 60 seconds** to trigger `CheckoutRateThrottle` and view the live cooldown modal.
3. **JWT Rotation:** Navigate to the **API Lab** tab in the UI to execute the authenticated health probe and rotate your SimpleJWT access token.

---

## 👨‍💻 Author

**Yasin** — [@yasin152-sketch](https://github.com/yasin152-sketch)

If you found this project helpful, consider giving it a ⭐ on GitHub!

**Live Website:** [VoucherVault — Encrypted Digital Vouchers](https://vouchervalut.vercel.app/)
