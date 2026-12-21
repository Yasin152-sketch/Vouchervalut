(function () {
  if (window.__vvRateLimitFetchWrapped) return;
  window.__vvRateLimitFetchWrapped = true;

  const originalFetch = window.fetch;
  if (typeof originalFetch !== "function") return;

  window.fetch = async function (...args) {
    const response = await originalFetch.call(window, ...args);

    if (response && response.status === 429) {
      const reqUrl = String(
        typeof args[0] === "string"
          ? args[0]
          : (args[0] && args[0].url) || "",
      ).toLowerCase();

      let waitSeconds = 60;
      const retryHeader = response.headers.get("Retry-After");
      const parsedHeader = Number(retryHeader);
      if (
        retryHeader &&
        Number.isFinite(parsedHeader) &&
        parsedHeader > 0
      ) {
        waitSeconds = parsedHeader;
      }

      let message =
        "Your rate limiting is ON! Too many requests detected. Please wait for the timer to finish.";

      if (reqUrl.includes("send-otp")) {
        message =
          "Email OTP limit reached (max 2 per minute). Your rate limiting is ON! Please wait for the timer to finish.";
      } else if (
        reqUrl.includes("auth/login") ||
        reqUrl.includes("auth/register") ||
        reqUrl.includes("verify-otp")
      ) {
        message =
          "Password login limit reached (max 6 per minute). Your rate limiting is ON! Please wait for the timer to finish.";
      } else if (reqUrl.includes("checkout")) {
        message =
          "You can claim a maximum of 3 vouchers per minute. Your rate limiting is ON! Please wait for the timer to finish.";
      }

      try {
        const data = await response.clone().json();
        const parsedWait = Number(data && data.wait_seconds);
        if (Number.isFinite(parsedWait) && parsedWait > 0) {
          waitSeconds = parsedWait;
        }
      } catch (_) {
        // Keep header/default waitSeconds
      }

      window.dispatchEvent(
        new CustomEvent("vv-rate-limited", {
          detail: { waitSeconds, message },
        }),
      );
    }

    return response;
  };
})();