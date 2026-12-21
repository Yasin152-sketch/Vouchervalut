function voucherVaultApp() {
  return {
    activeTab: "marketplace",
    authTab: "password",

    // Technical Demo Mode (Hidden by default for normal users)
    isDemoMode: false,
    secretTapCount: 0,
    secretTapTimer: null,

    // Auth state
    isAuthenticated: false,
    isAdmin: false,
    token: "",
    refreshToken: "",
    username: "",
    loginModalOpen: false,
    isLoggingIn: false,
    loginError: "",
    loginForm: { username: "", password: "" },
    registerForm: { username: "", password: "", confirm_password: "" },
    isRegistering: false,
    registerError: "",
    showRegisterPassword: false,

    // Wallet & Admin Balance Control state
    walletBalance: "0.00",
    managedWallets: [],
    targetWalletUsername: "",
    walletAction: "add",
    topupModalOpen: false,
    topupAmount: 1000,
    isToppingUp: false,

    // Vouchers & Orders state
    vouchers: [],
    myOrders: [],
    isLoadingVouchers: false,
    isLoadingOrders: false,
    searchQuery: "",
    selectedBrand: "ALL",
    claimingVoucherId: null,

    // Health & Diagnostics state
    healthResponse: null,

    // Decrypt Modal state
    revealModalOpen: false,
    claimedOrder: null,
    realVoucherCode: "",
    displayVoucherCode: "••••-••••-••••",
    isScrambling: false,
    scrambleInterval: null,
    hasCopied: false,

    // Rate Limit & Throttle state
    throttleModalOpen: false,
    throttleTitle: "Your Rate Limiting is ON!",
    throttleMessage:
      "Too many requests detected. Please wait for the timer to finish.",
    throttleSeconds: 60,
    throttleTotalSeconds: 60,
    throttleInterval: null,
    demoClaimTimestamps: [],

    // Dynamic QR Checkout State
    qrModalOpen: false,
    pendingQrVoucher: null,
    isVerifyingQr: false,

    // Scroll, Parallax & Debounced Icon Render state
    scrollObserver: null,
    parallaxTicking: false,
    iconRafId: null,

    // Backend Email 2FA & Auth State
    userPhoneNumber: "",
    enteredOtp: "",
    authStep: "phone",
    isSendingOtp: false,
    isVerifyingOtp: false,
    otpError: "",

    toasts: [],

    init() {
      const urlParams = new URLSearchParams(window.location.search);

      // Initialize Technical Demo Mode via ?demo=true/false or sessionStorage
      const demoParam = urlParams.get("demo");
      if (demoParam === "true") {
        this.isDemoMode = true;
        sessionStorage.setItem("vv_technical_demo_mode", "1");
      } else if (demoParam === "false") {
        this.isDemoMode = false;
        sessionStorage.removeItem("vv_technical_demo_mode");
      } else {
        this.isDemoMode =
          sessionStorage.getItem("vv_technical_demo_mode") === "1";
      }

      // Global shortcut: Ctrl + Shift + D (or Cmd + Shift + D on Mac)
      window.addEventListener("keydown", (e) => {
        if (
          (e.ctrlKey || e.metaKey) &&
          e.shiftKey &&
          e.key.toLowerCase() === "d"
        ) {
          e.preventDefault();
          this.toggleDemoMode();
        }
      });

      // Global Rate-Limit Event Listener (HTTP 429)
      window.addEventListener("vv-rate-limited", (e) => {
        const detail = e.detail || {};
        this.showThrottleModal(
          detail.waitSeconds || 60,
          detail.message ||
            "Your rate limiting is ON! Too many requests detected.",
        );
      });

      if (urlParams.get("access") && urlParams.get("username")) {
        this.token = urlParams.get("access");
        this.refreshToken = urlParams.get("refresh") || "";
        this.username = urlParams.get("username");
        localStorage.setItem("vv_token", this.token);
        localStorage.setItem("vv_refresh", this.refreshToken);
        localStorage.setItem("vv_username", this.username);
        window.history.replaceState(
          {},
          document.title,
          window.location.pathname,
        );
        this.showToast(
          `Signed in via OAuth as @${this.username}`,
          "success",
        );
      }

      // Stale-While-Revalidate: Instant 0ms hydration from localStorage
      try {
        const cachedVouchers = JSON.parse(
          localStorage.getItem("vv_vouchers_cache") || "null",
        );
        if (Array.isArray(cachedVouchers) && cachedVouchers.length > 0) {
          this.vouchers = cachedVouchers;
        }
      } catch {
        localStorage.removeItem("vv_vouchers_cache");
      }

      this.token = localStorage.getItem("vv_token") || "";
      this.refreshToken = localStorage.getItem("vv_refresh") || "";
      this.username = localStorage.getItem("vv_username") || "";
      this.isAdmin = localStorage.getItem("vv_is_admin") === "true";

      if (this.token) {
        this.isAuthenticated = true;
        this.walletBalance =
          localStorage.getItem("vv_wallet_balance") || "0.00";
        this.myOrders = this.loadSavedDemoOrders();
        Promise.all([this.fetchWallet(), this.fetchMyOrders()]);
      }

      this.initScrollMotionEngine();
      this.refreshIcons();
      this.loadVouchers();

      this.$watch("isDemoMode", (val) => {
        if (!val && this.activeTab === "diagnostics") {
          this.activeTab = "marketplace";
        }
        this.refreshIcons();
        this.observeScrollElements();
      });
      this.$watch("activeTab", () => {
        this.refreshIcons();
        this.observeScrollElements();
      });
      this.$watch("isAuthenticated", () => this.refreshIcons());
      this.$watch("isAdmin", () => this.refreshIcons());
      this.$watch("topupModalOpen", () => this.refreshIcons());
      this.$watch("vouchers", () => this.refreshIcons());
      this.$watch("myOrders", () => this.refreshIcons());
      this.$watch("throttleModalOpen", () => this.refreshIcons());
      this.$watch("qrModalOpen", () => this.refreshIcons());
      this.$watch("authTab", () => this.refreshIcons());
    },

    handleBrandTap() {
      this.secretTapCount += 1;

      if (this.secretTapTimer) {
        clearTimeout(this.secretTapTimer);
      }

      if (this.secretTapCount >= 3) {
        this.secretTapCount = 0;
        this.secretTapTimer = null;
        this.toggleDemoMode();
        return;
      }

      if (this.activeTab !== "marketplace") {
        this.switchTab("marketplace");
      }

      this.secretTapTimer = setTimeout(() => {
        this.secretTapCount = 0;
        this.secretTapTimer = null;
      }, 800);
    },

    toggleDemoMode() {
      this.isDemoMode = !this.isDemoMode;
      if (this.isDemoMode) {
        sessionStorage.setItem("vv_technical_demo_mode", "1");
        this.showToast("Technical Demo Mode enabled", "info");
      } else {
        sessionStorage.removeItem("vv_technical_demo_mode");
        if (this.activeTab === "diagnostics") {
          this.activeTab = "marketplace";
        }
        this.showToast("Technical Demo Mode hidden", "info");
      }
    },

    openAdminTopupModal() {
      if (!this.isAdmin) {
        this.showToast(
          "Only administrators can edit or upgrade balances.",
          "error",
        );
        return;
      }
      if (!this.targetWalletUsername) {
        this.targetWalletUsername = this.username;
      }
      this.fetchWallet();
      this.topupModalOpen = true;
    },

    async requestPhoneOtpBackend() {
      const targetEmail = (this.userPhoneNumber || "").trim();
      if (!targetEmail || !targetEmail.includes("@")) {
        this.loginError = "Please enter a valid email address.";
        return;
      }
      this.loginError = "";
      this.isSendingOtp = true;

      try {
        const res = await fetch("/api/v1/auth/send-otp/", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            email: targetEmail,
            phone: targetEmail,
          }),
        });
        const data = await res.json();
        if (!res.ok)
          throw new Error(
            data.error || "Failed to send OTP. Please try again.",
          );

        this.authStep = "otp";
        this.showToast(data.message, "info");
      } catch (err) {
        this.loginError = err.message;
      } finally {
        this.isSendingOtp = false;
        this.refreshIcons();
      }
    },

    async verifyPhoneOtpBackend() {
      if (!this.enteredOtp || this.enteredOtp.length < 6) {
        this.otpError = "Please enter the complete 6-digit OTP.";
        return;
      }
      this.otpError = "";
      this.isVerifyingOtp = true;

      try {
        const res = await fetch("/api/v1/auth/verify-otp/", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            phone: this.userPhoneNumber,
            otp: this.enteredOtp,
          }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Verification failed");

        this.token = data.access;
        this.refreshToken = data.refresh || "";
        this.username = data.username;
        this.walletBalance = data.wallet_balance || "0.00";
        this.isAdmin = Boolean(data.is_admin);
        this.isAuthenticated = true;

        localStorage.setItem("vv_token", this.token);
        localStorage.setItem("vv_refresh", this.refreshToken);
        localStorage.setItem("vv_username", this.username);
        localStorage.setItem("vv_is_admin", String(this.isAdmin));
        localStorage.setItem("vv_wallet_balance", this.walletBalance);

        this.loginModalOpen = false;
        this.authStep = "phone";
        this.enteredOtp = "";
        this.showToast(
          `Logged in successfully as @${this.username}`,
          "success",
        );

        await Promise.all([this.fetchWallet(), this.fetchMyOrders()]);
      } catch (err) {
        this.otpError = err.message;
      } finally {
        this.isVerifyingOtp = false;
        this.refreshIcons();
      }
    },

    async socialOAuthLogin(provider) {
      try {
        const res = await fetch(`/api/v1/auth/social/${provider}/`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
        });

        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.error || "Social login failed");
        }

        this.token = data.access;
        this.refreshToken = data.refresh || "";
        this.username = data.username;
        this.walletBalance = data.wallet_balance || "0.00";
        this.isAdmin = Boolean(data.is_admin);
        this.isAuthenticated = true;

        localStorage.setItem("vv_token", this.token);
        localStorage.setItem("vv_refresh", this.refreshToken);
        localStorage.setItem("vv_username", this.username);
        localStorage.setItem("vv_is_admin", String(this.isAdmin));
        localStorage.setItem("vv_wallet_balance", this.walletBalance);

        this.loginModalOpen = false;
        this.showToast(
          `Authenticated with ${provider.toUpperCase()}`,
          "success",
        );
        await Promise.all([this.fetchWallet(), this.fetchMyOrders()]);
      } catch (err) {
        this.showToast(
          err.message || "Social authentication failed",
          "error",
        );
      }
    },

    initiateSocialAuth(provider) {
      this.socialOAuthLogin(provider);
    },

    initScrollMotionEngine() {
      const prefersReducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)",
      ).matches;

      if (!prefersReducedMotion && "IntersectionObserver" in window) {
        this.scrollObserver = new IntersectionObserver(
          (entries) => {
            entries.forEach((entry) => {
              if (entry.isIntersecting) {
                entry.target.classList.add("is-visible");
                this.scrollObserver.unobserve(entry.target);
              }
            });
          },
          {
            root: null,
            rootMargin: "0px 0px -48px 0px",
            threshold: 0.08,
          },
        );
      }

      this.observeScrollElements();

      if (!prefersReducedMotion) {
        const updateParallax = () => {
          const scrollY =
            window.pageYOffset || document.documentElement.scrollTop;
          const layers = document.querySelectorAll(
            "[data-parallax-speed]",
          );
          layers.forEach((layer) => {
            const speed =
              parseFloat(layer.getAttribute("data-parallax-speed")) || 0;
            const yOffset = (scrollY * speed).toFixed(2);
            layer.style.transform = `translate3d(0, ${yOffset}px, 0)`;
          });
          this.parallaxTicking = false;
        };

        window.addEventListener(
          "scroll",
          () => {
            if (!this.parallaxTicking) {
              window.requestAnimationFrame(updateParallax);
              this.parallaxTicking = true;
            }
          },
          { passive: true },
        );
      }
    },

    observeScrollElements() {
      this.$nextTick(() => {
        const elements = document.querySelectorAll(
          ".scroll-reveal:not(.is-visible)",
        );
        if (!this.scrollObserver) {
          elements.forEach((el) => el.classList.add("is-visible"));
          return;
        }
        elements.forEach((el) => this.scrollObserver.observe(el));
      });
    },

    switchTab(tab) {
      if (tab === "diagnostics" && !this.isDemoMode) {
        return;
      }
      this.activeTab = tab;
      if (tab === "wallet" && this.isAuthenticated) this.fetchWallet();
      if (tab === "orders" && this.isAuthenticated) this.fetchMyOrders();
      this.refreshIcons();
      this.observeScrollElements();
    },

    refreshIcons() {
      if (this.iconRafId) {
        cancelAnimationFrame(this.iconRafId);
      }
      this.iconRafId = requestAnimationFrame(() => {
        this.iconRafId = null;
        if (window.lucide) {
          lucide.createIcons({
            attrs: {
              "stroke-width": 1.75,
            },
          });
        }
      });
    },

    showToast(message, type = "info") {
      if (this.toasts.some((t) => t.message === message)) {
        return;
      }
      if (this.toasts.length >= 2) {
        this.toasts.shift();
      }
      const id = Date.now() + Math.random();
      this.toasts.push({ id, message, type });
      setTimeout(() => {
        this.toasts = this.toasts.filter((t) => t.id !== id);
      }, 3500);
    },

    initiateQrCheckout(voucher) {
      if (voucher.status === "CLAIMED") return;

      if (!this.isAuthenticated) {
        this.showToast("Sign in to generate payment QR", "info");
        this.loginModalOpen = true;
        return;
      }

      if (
        parseFloat(this.walletBalance || 0) <
        parseFloat(voucher.sale_price || 0)
      ) {
        if (this.isAdmin) {
          this.showToast(
            "Insufficient wallet balance. Upgrade balance from Admin panel.",
            "error",
          );
          this.openAdminTopupModal();
        } else {
          this.showToast(
            "Insufficient wallet balance. Contact an admin to upgrade your balance.",
            "error",
          );
        }
        return;
      }

      this.pendingQrVoucher = voucher;
      this.qrModalOpen = true;

      this.$nextTick(() => {
        const canvas = document.getElementById("dynamicVoucherQr");
        if (canvas && window.QRious) {
          const upiPayload = encodeURI(
            `upi://pay?pa=success@razorpay&pn=VoucherVault&am=${voucher.sale_price}&cu=INR&tn=Order_${voucher.id}`,
          );
          new QRious({
            element: canvas,
            value: upiPayload,
            size: 144,
            level: "H",
            background: "#ffffff",
            foreground: "#08090d",
          });
        }
        this.refreshIcons();
      });
    },

    async confirmQrPayment() {
      if (!this.pendingQrVoucher || this.isVerifyingQr) return;
      const targetVoucher = this.pendingQrVoucher;
      this.isVerifyingQr = true;
      this.qrModalOpen = false;
      try {
        await this.claimVoucher(targetVoucher);
      } finally {
        this.isVerifyingQr = false;
      }
    },

    get passwordStrength() {
      const pwd = this.registerForm.password || "";
      const checks = {
        length: pwd.length >= 8,
        upper: /[A-Z]/.test(pwd),
        lower: /[a-z]/.test(pwd),
        number: /[0-9]/.test(pwd),
        special: /[^A-Za-z0-9\s]/.test(pwd),
      };
      const score = Object.values(checks).filter(Boolean).length;
      let label = "Weak";
      let color = "#f43f5e";
      if (score === 3) {
        label = "Fair";
        color = "#f59e0b";
      } else if (score === 4) {
        label = "Good";
        color = "#38bdf8";
      } else if (score === 5) {
        label = "Strong";
        color = "#10b981";
      }

      const missing = [];
      if (!checks.length) missing.push("8+ chars");
      if (!checks.upper) missing.push("uppercase letter");
      if (!checks.lower) missing.push("lowercase letter");
      if (!checks.number) missing.push("number");
      if (!checks.special) missing.push("symbol (@#$!)");

      return {
        score,
        percent: Math.max(12, score * 20),
        label,
        color,
        checks,
        suggestion: missing.length
          ? "Add: " + missing.join(", ")
          : "Great! Strong password ready.",
      };
    },

    suggestStrongPassword() {
      const upper = "ABCDEFGHJKLMNPQRSTUVWXYZ";
      const lower = "abcdefghijkmnopqrstuvwxyz";
      const digits = "23456789";
      const symbols = "@#$!&*";
      const all = upper + lower + digits + symbols;
      const pick = (set) => set[Math.floor(Math.random() * set.length)];

      const chars = [
        pick(upper),
        pick(lower),
        pick(digits),
        pick(symbols),
      ];
      while (chars.length < 12) {
        chars.push(pick(all));
      }
      for (let i = chars.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [chars[i], chars[j]] = [chars[j], chars[i]];
      }
      const generated = chars.join("");
      this.registerForm.password = generated;
      this.registerForm.confirm_password = generated;
      this.showRegisterPassword = true;
      this.registerError = "";
      this.refreshIcons();
    },

    async submitRegister() {
      this.registerError = "";
      const username = (this.registerForm.username || "").trim();
      const password = this.registerForm.password || "";
      const confirmPassword = this.registerForm.confirm_password || "";

      if (!/^[A-Za-z0-9_.-]{3,30}$/.test(username)) {
        this.registerError =
          "Username must be 3-30 chars (letters, numbers, _, ., - only).";
        return;
      }
      if (this.passwordStrength.score < 5) {
        this.registerError =
          "Please use a strong password (8+ chars, uppercase, lowercase, number, and symbol).";
        return;
      }
      if (password !== confirmPassword) {
        this.registerError = "Passwords do not match.";
        return;
      }

      this.isRegistering = true;
      try {
        const response = await fetch("/api/v1/auth/register/", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            username,
            password,
            confirm_password: confirmPassword,
          }),
        });

        if (response.status === 429) {
          return;
        }

        // const data = await response.json();
        // if (!response.ok) {
        //   throw new Error(
        //     data.error || data.detail || "Account creation failed.",
        //   );
        // }

        const contentType = response.headers.get("content-type") || "";
        if (!contentType.includes("application/json")) {
          throw new Error(
            `Server returned HTTP ${response.status}. Verify /api/v1/auth/register/ and restart server.`,
          );
        }
        const data = await response.json();
        const createdUsername = data.username || username;
        this.registerForm = {
          username: "",
          password: "",
          confirm_password: "",
        };
        this.showRegisterPassword = false;
        this.loginError = "";
        this.loginForm = {
          username: createdUsername,
          password: "",
        };
        this.authTab = "password";
        this.showToast(
          `Account @${createdUsername} created! Sign in with your password.`,
          "success",
        );
      } catch (err) {
        this.registerError =
          err.message || "Unable to create account. Please try again.";
      } finally {
        this.isRegistering = false;
        this.refreshIcons();
      }
    },

    async submitLogin() {
      this.isLoggingIn = true;
      this.loginError = "";

      try {
        const response = await fetch("/api/v1/auth/login/", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(this.loginForm),
        });

        const data = await response.json();
        if (!response.ok) {
          throw new Error(
            data.detail || data.error || "Invalid credentials",
          );
        }

        this.token = data.access;
        this.refreshToken = data.refresh || "";
        this.username = data.username || this.loginForm.username;
        this.isAdmin = Boolean(data.is_admin);
        this.isAuthenticated = true;

        localStorage.setItem("vv_token", this.token);
        localStorage.setItem("vv_refresh", this.refreshToken);
        localStorage.setItem("vv_username", this.username);
        localStorage.setItem("vv_is_admin", String(this.isAdmin));

        this.loginModalOpen = false;
        this.loginForm = { username: "", password: "" };
        this.showToast(`Signed in as @${this.username}`, "success");

        await Promise.all([this.fetchWallet(), this.fetchMyOrders()]);
      } catch (err) {
        this.loginError =
          err.message ||
          "Backend unreachable. Please verify server status.";
      } finally {
        this.isLoggingIn = false;
        this.refreshIcons();
      }
    },

    async refreshJwtToken() {
      if (!this.refreshToken) {
        this.showToast(
          "Sign in first to obtain a refresh token",
          "error",
        );
        this.loginModalOpen = true;
        return;
      }
      try {
        const res = await fetch("/api/v1/auth/refresh/", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ refresh: this.refreshToken }),
        });
        const data = await res.json();
        if (!res.ok)
          throw new Error(data.detail || "Token refresh failed");

        this.token = data.access;
        if (data.refresh) this.refreshToken = data.refresh;
        localStorage.setItem("vv_token", this.token);
        localStorage.setItem("vv_refresh", this.refreshToken);
        this.showToast("Access token rotated", "success");
      } catch (err) {
        this.showToast(
          err.message || "Token refresh failed. Please sign in again.",
          "error",
        );
      }
    },

    logout() {
      this.token = "";
      this.refreshToken = "";
      this.username = "";
      this.isAuthenticated = false;
      this.isAdmin = false;
      this.walletBalance = "0.00";
      this.managedWallets = [];
      this.targetWalletUsername = "";
      this.topupModalOpen = false;
      this.myOrders = [];
      localStorage.removeItem("vv_token");
      localStorage.removeItem("vv_refresh");
      localStorage.removeItem("vv_username");
      localStorage.removeItem("vv_is_admin");
      localStorage.removeItem("vv_wallet_balance");
      this.showToast("Signed out", "info");
    },

    async fetchWallet() {
      if (!this.token) return;
      try {
        const res = await fetch("/api/v1/orders/wallet/", {
          headers: { Authorization: `Bearer ${this.token}` },
          cache: "no-store",
        });
        if (res.status === 401) {
          this.logout();
          return;
        }
        if (res.ok) {
          const data = await res.json();
          this.walletBalance = data.wallet_balance || "0.00";
          this.isAdmin = Boolean(data.is_admin);
          localStorage.setItem("vv_is_admin", String(this.isAdmin));
          localStorage.setItem("vv_wallet_balance", this.walletBalance);

          if (this.isAdmin && Array.isArray(data.managed_wallets)) {
            this.managedWallets = data.managed_wallets;
            if (
              !this.targetWalletUsername ||
              !this.managedWallets.some(
                (u) => u.username === this.targetWalletUsername,
              )
            ) {
              this.targetWalletUsername =
                this.username || (this.managedWallets[0]?.username ?? "");
            }
          } else {
            this.managedWallets = [];
            this.topupModalOpen = false;
          }
        }
      } catch (e) {
        console.warn("Wallet fetch error:", e);
      }
    },

    async submitTopup() {
      if (!this.token) {
        this.topupModalOpen = false;
        this.loginModalOpen = true;
        return;
      }

      if (!this.isAdmin) {
        this.topupModalOpen = false;
        this.showToast(
          "Access Denied: Only administrators can edit or upgrade balances.",
          "error",
        );
        return;
      }

      this.isToppingUp = true;
      try {
        const targetUser = this.targetWalletUsername || this.username;
        const res = await fetch("/api/v1/orders/wallet/", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${this.token}`,
          },
          body: JSON.stringify({
            username: targetUser,
            action: this.walletAction,
            amount: this.topupAmount,
          }),
        });

        const data = await res.json();
        if (!res.ok) {
          throw new Error(
            data.error || data.detail || "Balance update failed",
          );
        }

        await this.fetchWallet();
        this.topupModalOpen = false;
        this.triggerConfetti();
        this.showToast(data.message || "Balance updated", "success");
      } catch (err) {
        this.showToast(
          err.message || "Balance update rejected by server",
          "error",
        );
      } finally {
        this.isToppingUp = false;
        this.refreshIcons();
      }
    },

    async loadVouchers(attempt = 1, manual = false) {
      const currentAttempt = typeof attempt === "number" ? attempt : 1;
      const isManual = Boolean(manual);
      if (currentAttempt === 1 && this.isLoadingVouchers) return;

      this.isLoadingVouchers = true;
      let shouldRetry = false;

      try {
        const headers = { Accept: "application/json" };
        let res = await fetch("/api/v1/vouchers/", {
          headers,
          cache: "no-store",
        });

        if ((res.status === 401 || res.status === 403) && this.token) {
          res = await fetch("/api/v1/vouchers/", {
            headers: {
              ...headers,
              Authorization: `Bearer ${this.token}`,
            },
            cache: "no-store",
          });
        }

        if (res.ok) {
          const data = await res.json();
          const list = Array.isArray(data) ? data : data.results || [];
          this.vouchers = list;
          if (list.length > 0) {
            localStorage.setItem(
              "vv_vouchers_cache",
              JSON.stringify(list),
            );
          } else {
            localStorage.removeItem("vv_vouchers_cache");
          }
          if (isManual) {
            this.showToast("Vouchers synced", "success");
          }
        } else if (currentAttempt < 3 && res.status >= 500) {
          shouldRetry = true;
        } else {
          console.error(
            `Vouchers API error: HTTP ${res.status} ${res.statusText}`,
          );
          if (isManual) {
            this.showToast(
              `Unable to load vouchers (HTTP ${res.status}).`,
              "error",
            );
          }
        }
      } catch (e) {
        if (currentAttempt < 3) {
          shouldRetry = true;
        } else {
          console.error("Vouchers API network error:", e);
          if (isManual) {
            this.showToast(
              "Connection issue. Please check your internet and try again.",
              "error",
            );
          }
        }
      } finally {
        if (shouldRetry) {
          setTimeout(() => {
            this.loadVouchers(currentAttempt + 1, isManual);
          }, 1200 * currentAttempt);
        } else {
          this.isLoadingVouchers = false;
          this.refreshIcons();
        }
      }
    },

    getDemoOrdersStorageKey() {
      const userKey = (this.username || "").trim().toLowerCase();
      return userKey ? `vv_demo_orders_${userKey}` : null;
    },

    loadSavedDemoOrders() {
      const key = this.getDemoOrdersStorageKey();
      if (!key) return [];
      try {
        const parsed = JSON.parse(localStorage.getItem(key) || "[]");
        return Array.isArray(parsed) ? parsed : [];
      } catch {
        localStorage.removeItem(key);
        return [];
      }
    },

    saveDemoOrder(order) {
      const key = this.getDemoOrdersStorageKey();
      if (!key || !order || !order.order_id) return;
      try {
        const existing = this.loadSavedDemoOrders();
        const filtered = existing.filter(
          (o) => o.order_id !== order.order_id,
        );
        filtered.unshift({ ...order, is_demo: true });
        localStorage.setItem(key, JSON.stringify(filtered.slice(0, 50)));
      } catch (e) {
        console.warn("Unable to save demo order locally:", e);
      }
    },

    async fetchMyOrders(manual = false) {
      if (!this.token) return;
      this.isLoadingOrders = true;
      try {
        const res = await fetch("/api/v1/orders/my-orders/", {
          headers: { Authorization: `Bearer ${this.token}` },
          cache: "no-store",
        });
        if (res.status === 401) {
          this.logout();
          return;
        }
        if (res.ok) {
          const data = await res.json();
          const serverOrders = Array.isArray(data)
            ? data
            : data.results || [];
          const serverIds = new Set(serverOrders.map((o) => o.order_id));

          const savedDemoOrders = this.loadSavedDemoOrders();
          const memoryDemoOrders = this.myOrders.filter((o) => o.is_demo);

          const mergedDemoMap = new Map();
          [...memoryDemoOrders, ...savedDemoOrders].forEach((ord) => {
            if (ord && ord.order_id && !serverIds.has(ord.order_id)) {
              mergedDemoMap.set(ord.order_id, ord);
            }
          });

          this.myOrders = [...mergedDemoMap.values(), ...serverOrders];
          if (manual) {
            this.showToast("Vault refreshed", "info");
          }
        } else if (manual) {
          this.showToast("Failed to refresh vault", "error");
        }
      } catch (e) {
        console.warn("Orders history error:", e);
        if (manual) {
          this.showToast("Could not refresh vault", "error");
        }
      } finally {
        this.isLoadingOrders = false;
      }
    },

    async checkHealthEndpoint() {
      if (!this.token) {
        this.showToast("Sign in first to test health probe", "info");
        this.loginModalOpen = true;
        return;
      }
      try {
        const res = await fetch("/api/v1/orders/health/", {
          headers: { Authorization: `Bearer ${this.token}` },
        });
        const data = await res.json();
        if (!res.ok)
          throw new Error(data.detail || "Health probe failed");
        this.healthResponse = data;
        this.showToast("Health probe 200 OK", "success");
      } catch (err) {
        this.showToast(err.message || "Health probe failed", "error");
      }
    },

    loadSampleVouchers(silent = false) {
      this.vouchers = [
        {
          id: 101,
          brand: "Amazon",
          title: "₹1,000 Prime Shopping Pass",
          original_price: "1000.00",
          sale_price: "820.00",
          status: "AVAILABLE",
          is_demo: true,
        },
        {
          id: 102,
          brand: "Steam",
          title: "$20 Global Wallet Voucher",
          original_price: "1650.00",
          sale_price: "1399.00",
          status: "AVAILABLE",
          is_demo: true,
        },
        {
          id: 103,
          brand: "Netflix",
          title: "Premium 4K UHD 3-Month Pass",
          original_price: "1949.00",
          sale_price: "1499.00",
          status: "AVAILABLE",
          is_demo: true,
        },
        {
          id: 104,
          brand: "Spotify",
          title: "6-Month Individual Premium Code",
          original_price: "719.00",
          sale_price: "499.00",
          status: "AVAILABLE",
          is_demo: true,
        },
        {
          id: 105,
          brand: "Swiggy",
          title: "₹500 Gourmet Food Voucher",
          original_price: "500.00",
          sale_price: "380.00",
          status: "AVAILABLE",
          is_demo: true,
        },
        {
          id: 106,
          brand: "Apple",
          title: "₹2,000 App Store & iTunes Pass",
          original_price: "2000.00",
          sale_price: "1750.00",
          status: "AVAILABLE",
          is_demo: true,
        },
      ];
      if (!silent) {
        this.showToast("Sample preview passes loaded", "info");
      }
      this.refreshIcons();
    },

    get uniqueBrands() {
      const brands = this.vouchers.map((v) => v.brand).filter(Boolean);
      return [...new Set(brands)];
    },

    get filteredVouchers() {
      return this.vouchers.filter((v) => {
        const matchesSearch =
          !this.searchQuery ||
          (v.title &&
            v.title
              .toLowerCase()
              .includes(this.searchQuery.toLowerCase())) ||
          (v.brand &&
            v.brand
              .toLowerCase()
              .includes(this.searchQuery.toLowerCase()));
        const matchesBrand =
          this.selectedBrand === "ALL" || v.brand === this.selectedBrand;
        return matchesSearch && matchesBrand;
      });
    },

    getDiscountBadge(voucher) {
      const orig = parseFloat(voucher.original_price);
      const sale = parseFloat(voucher.sale_price);
      if (!orig || !sale || orig <= sale) return "DISCOUNT";
      const pct = Math.round(((orig - sale) / orig) * 100);
      return `${pct}% OFF`;
    },

    async claimVoucher(voucher) {
      if (voucher.status === "CLAIMED") return;

      if (!this.isAuthenticated) {
        this.showToast("Sign in to claim voucher", "info");
        this.loginModalOpen = true;
        return;
      }

      if (
        parseFloat(this.walletBalance || 0) <
        parseFloat(voucher.sale_price || 0)
      ) {
        if (this.isAdmin) {
          this.showToast("Insufficient wallet balance", "error");
          this.openAdminTopupModal();
        } else {
          this.showToast(
            "Insufficient wallet balance. Contact an admin to upgrade your balance.",
            "error",
          );
        }
        return;
      }

      this.claimingVoucherId = voucher.id;

      // Unified Server-Backed Checkout Flow (Live & Demo Passes)
      try {
        const idempotencyKey =
          "IDEM-" +
          Math.random().toString(36).substring(2, 12) +
          "-" +
          Date.now();

        const res = await fetch("/api/v1/orders/checkout/", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${this.token}`,
            "X-Idempotency-Key": idempotencyKey,
          },
          body: JSON.stringify({
            voucher_id: voucher.id,
            idempotency_key: idempotencyKey,
            is_demo: Boolean(voucher.is_demo),
          }),
        });

        if (res.status === 429) {
          return;
        }

        if (res.status === 401) {
          this.logout();
          this.loginModalOpen = true;
          return;
        }

        const data = await res.json();

        if (!res.ok) {
          this.showToast(
            data.error || data.detail || "Voucher claim failed",
            "error",
          );
          return;
        }

        const confirmedOrder = {
          order_id: data.order_id,
          brand: data.brand || voucher.brand,
          title: data.title || voucher.title,
          amount_paid:
            data.amount_paid ||
            data.amount_deducted ||
            voucher.sale_price,
          status: data.status || "COMPLETED",
          revealed_voucher_code:
            data.revealed_voucher_code || "VAULT-SEC-PASS",
          created_at: data.created_at || "Just now",
          is_demo: Boolean(voucher.is_demo || data.is_demo),
        };

        this.claimedOrder = data;
        this.realVoucherCode = confirmedOrder.revealed_voucher_code;
        if (
          data.remaining_wallet_balance !== undefined &&
          data.remaining_wallet_balance !== null
        ) {
          this.walletBalance = String(data.remaining_wallet_balance);
          localStorage.setItem("vv_wallet_balance", this.walletBalance);
        }
        voucher.status = "CLAIMED";

        // Keep SWR voucher cache in sync for live vouchers only
        if (!voucher.is_demo) {
          const liveVouchers = this.vouchers.filter((v) => !v.is_demo);
          if (liveVouchers.length > 0) {
            localStorage.setItem(
              "vv_vouchers_cache",
              JSON.stringify(liveVouchers),
            );
          }
        }

        if (confirmedOrder.is_demo) {
          this.saveDemoOrder(confirmedOrder);
        }

        if (
          !this.myOrders.some(
            (o) => o.order_id === confirmedOrder.order_id,
          )
        ) {
          this.myOrders.unshift(confirmedOrder);
        }

        this.triggerConfetti();
        this.revealModalOpen = true;
        this.hasCopied = false;
        this.startMatrixScramble(this.realVoucherCode);

        await Promise.all([this.fetchWallet(), this.fetchMyOrders()]);
        this.showToast(
          "Voucher claimed & saved to Decrypted Vault",
          "success",
        );
      } catch (err) {
        this.showToast(
          err.message || "Checkout request failed. Please try again.",
          "error",
        );
      } finally {
        this.claimingVoucherId = null;
        this.refreshIcons();
      }
    },

    get throttleProgress() {
      if (this.throttleSeconds <= 0) return 100;
      const total = Math.max(1, this.throttleTotalSeconds || 60);
      return Math.max(
        0,
        Math.min(100, (this.throttleSeconds / total) * 100),
      );
    },

    formatThrottleTime(totalSeconds) {
      const safe = Math.max(0, Math.floor(Number(totalSeconds) || 0));
      const mins = Math.floor(safe / 60);
      const secs = safe % 60;
      return (
        String(mins).padStart(2, "0") +
        ":" +
        String(secs).padStart(2, "0")
      );
    },

    checkDemoCheckoutThrottle() {
      const now = Date.now();
      this.demoClaimTimestamps = this.demoClaimTimestamps.filter(
        (ts) => now - ts < 60000,
      );
      if (this.demoClaimTimestamps.length >= 3) {
        const oldest = this.demoClaimTimestamps[0];
        const waitSec = Math.max(
          1,
          Math.ceil((60000 - (now - oldest)) / 1000),
        );
        this.showThrottleModal(
          waitSec,
          "You can claim a maximum of 3 vouchers per minute. Your rate limiting is ON! Please wait for the timer to finish.",
        );
        return false;
      }
      this.demoClaimTimestamps.push(now);
      return true;
    },

    showThrottleModal(seconds = 60, customMessage = "") {
      const parsed = Number(seconds);
      const safeSeconds =
        Number.isFinite(parsed) && parsed > 0 ? Math.ceil(parsed) : 60;

      this.throttleTitle = "Your Rate Limiting is ON!";
      this.throttleMessage =
        customMessage ||
        "Your rate limiting is ON! Too many requests detected. Please wait for the timer to finish.";
      this.throttleTotalSeconds = safeSeconds;
      this.throttleSeconds = safeSeconds;
      this.throttleModalOpen = true;
      this.refreshIcons();

      if (this.throttleInterval) {
        clearInterval(this.throttleInterval);
        this.throttleInterval = null;
      }

      const endTime = Date.now() + safeSeconds * 1000;
      this.throttleInterval = setInterval(() => {
        const remaining = Math.max(
          0,
          Math.ceil((endTime - Date.now()) / 1000),
        );
        this.throttleSeconds = remaining;
        if (remaining <= 0) {
          clearInterval(this.throttleInterval);
          this.throttleInterval = null;
        }
      }, 1000);
    },

    closeThrottleModal() {
      this.throttleModalOpen = false;
      if (this.throttleInterval) {
        clearInterval(this.throttleInterval);
        this.throttleInterval = null;
      }
    },

    openOrderReveal(ord) {
      this.claimedOrder = ord;
      this.realVoucherCode = ord.revealed_voucher_code;
      this.revealModalOpen = true;
      this.hasCopied = false;
      this.startMatrixScramble(this.realVoucherCode);
    },

    closeRevealModal() {
      if (this.scrambleInterval) {
        clearInterval(this.scrambleInterval);
        this.scrambleInterval = null;
      }
      this.revealModalOpen = false;
      this.isScrambling = false;
      this.realVoucherCode = "";
      this.displayVoucherCode = "••••-••••-••••";
      this.hasCopied = false;
    },

    triggerConfetti() {
      if (window.confetti) {
        confetti({ particleCount: 55, spread: 60, origin: { y: 0.65 } });
      }
    },

    startMatrixScramble(finalCode) {
      if (this.scrambleInterval) {
        clearInterval(this.scrambleInterval);
        this.scrambleInterval = null;
      }
      this.isScrambling = true;
      const chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
      let iterations = 0;
      const maxIterations = 16;

      this.scrambleInterval = setInterval(() => {
        this.displayVoucherCode = finalCode
          .split("")
          .map((char, index) => {
            if (char === "-" || char === " ") return char;
            if (index < (iterations / maxIterations) * finalCode.length) {
              return finalCode[index];
            }
            return chars[Math.floor(Math.random() * chars.length)];
          })
          .join("");

        iterations++;
        if (iterations > maxIterations) {
          clearInterval(this.scrambleInterval);
          this.scrambleInterval = null;
          this.displayVoucherCode = finalCode;
          this.isScrambling = false;
        }
      }, 40);
    },

    copyVoucherCode() {
      if (!this.realVoucherCode) return;
      const fallbackCopy = () => {
        const input = document.createElement("textarea");
        input.value = this.realVoucherCode;
        document.body.appendChild(input);
        input.select();
        document.execCommand("copy");
        document.body.removeChild(input);
      };

      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard
          .writeText(this.realVoucherCode)
          .catch(() => fallbackCopy());
      } else {
        fallbackCopy();
      }

      this.hasCopied = true;
      this.showToast("Copied to clipboard", "success");
      this.refreshIcons();
      setTimeout(() => {
        this.hasCopied = false;
        this.refreshIcons();
      }, 2500);
    },
  };
}