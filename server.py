# ==========================================================================
# پچ همروش: تطبیق TP و SL با قیمت لحظه‌ای والکس (فقط دو تکه، بقیه‌ی فایل دست‌نخورده)
# ==========================================================================


# ---------- تکه ۱: این تابع را درست «بالای» class HamraveshWebhookHandler اضافه کن ----------
WALLEX_RATIO_MIN = 0.97   # اگر نسبت قیمت والکس به قیمت مرجع خارج از این بازه بود،
WALLEX_RATIO_MAX = 1.03   # داده مشکوک است و معامله انجام نمی‌شود


def adapt_levels_to_wallex(symbol, ref_price, tp, sl):
    """
    ref_price = قیمت جهانی لحظه‌ی کلیک (از رندر).  wp = قیمت لحظه‌ای والکس.
    ratio = wp / ref_price  →  TP و SL هر دو در همین نسبت ضرب می‌شوند،
    یعنی فاصله‌ی درصدی TP/SL از قیمت، روی والکس هم همان‌طور که در سیگنال بود می‌ماند.
    خروجی None یعنی تطبیق ممکن نیست (معامله نباید انجام شود).
    """
    try:
        base = symbol.split('/')[0]
        wp = trader.get_wallex_price(f"{base}USDT")
        ref, tp, sl = float(ref_price), float(tp), float(sl)
        if not wp or ref <= 0:
            return None
        ratio = wp / ref
        if not (WALLEX_RATIO_MIN <= ratio <= WALLEX_RATIO_MAX):
            logger.warning(f"نسبت قیمت والکس/مرجع برای {symbol} غیرعادی است ({ratio:.4f}) - تطبیق لغو شد.")
            return None
        tp_w, sl_w = round(tp * ratio, 6), round(sl * ratio, 6)
        if wp >= tp_w or wp <= sl_w:
            return None
        return {"wallex_price": wp, "ratio": ratio, "tp": tp_w, "sl": sl_w}
    except Exception as e:
        logger.error(f"خطا در تطبیق با قیمت والکس: {e}")
        return None


# ---------- تکه ۲: در do_POST، کل بلوک «if action == "execute_trade":» را با این جایگزین کن ----------
# (تورفتگی‌ها با داخل try: در do_POST هماهنگ است - ۱۲ فاصله برای خط if)
"""
            if action == "execute_trade":
                symbol = data.get("symbol")
                side = data.get("side")
                price = data.get("price")
                dynamic_tp = data.get("tp1")
                dynamic_sl = data.get("sl")
                logger.info(f"دستور اجرای معامله از رندر دریافت شد: {symbol} | سمت: {side}")

                if data.get("adapt_to_wallex") and side == "BUY":
                    adapted = adapt_levels_to_wallex(symbol, data.get("ref_price") or price, dynamic_tp, dynamic_sl)
                    if adapted is None:
                        notifier.send_to_render({
                            "action": "trade_info",
                            "text": f"⛔ تطبیق {symbol} با قیمت لحظه‌ای والکس ممکن نبود "
                                    f"(قیمت والکس در دسترس نبود، نسبت غیرعادی بود یا قیمت از TP/SL گذشته بود). معامله انجام نشد."
                        })
                        notifier.send_to_render({"action": "trade_failed", "symbol": symbol, "side": side})
                        self.send_response(200)
                        self.send_header("Content-type", "application/json")
                        self.end_headers()
                        self.wfile.write(json.dumps({"status": "success", "message": "Adapt failed"}).encode('utf-8'))
                        return
                    price = adapted["wallex_price"]          # قیمت واقعی والکس برای محاسبه‌ی مقدار خرید
                    dynamic_tp = adapted["tp"]
                    dynamic_sl = adapted["sl"]
                    notifier.send_to_render({
                        "action": "trade_info",
                        "text": f"🇮🇷 تطبیق با والکس برای {symbol}:\n"
                                f"قیمت والکس: {price}\n"
                                f"ضریب تطبیق: {adapted['ratio']:.4f}\n"
                                f"TP نهایی: {dynamic_tp}\n"
                                f"SL نهایی: {dynamic_sl}"
                    })

                trade_result = trader.execute_spot_order(symbol, side, price, dynamic_tp, dynamic_sl)

                if trade_result:
                    # close_trade یا سایر فیدبک‌ها — trade_opened را به رندر نمی‌فرستیم
                    if trade_result.get("action") != "trade_opened":
                        notifier.send_to_render(trade_result)
                elif side == "BUY":
                    # خرید در صرافی انجام نشد — به رندر خبر بده تا پوزیشن ساختگی را پاک کند
                    notifier.send_to_render({
                        "action": "trade_failed",
                        "symbol": symbol,
                        "side": side
                    })
                    logger.warning(f"trade_failed برای {symbol} به رندر اعلام شد.")
"""
