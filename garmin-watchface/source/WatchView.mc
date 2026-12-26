import Toybox.Graphics;
import Toybox.Lang;
import Toybox.System;
import Toybox.Time;
import Toybox.WatchUi;

// All coordinates are in a 320x360 design space (same as tools/generate.py).
class WatchView extends WatchUi.WatchFace {
    private const INK = 0x111111;
    private const SEGMENTS = [0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F];
    private const DAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"];
    // Letter strokes on a 2x4 grid: each stroke is [x0, y0, x1, y1, ...].
    private const LETTERS = {
        'A' => [[0,4, 0,0, 2,0, 2,4], [0,2, 2,2]],
        'D' => [[0,0, 1,0, 2,1, 2,3, 1,4, 0,4, 0,0]],
        'E' => [[2,0, 0,0, 0,4, 2,4], [0,2, 2,2]],
        'F' => [[2,0, 0,0, 0,4], [0,2, 2,2]],
        'H' => [[0,0, 0,4], [2,0, 2,4], [0,2, 2,2]],
        'I' => [[0,0, 2,0], [1,0, 1,4], [0,4, 2,4]],
        'M' => [[0,4, 0,0, 1,2, 2,0, 2,4]],
        'N' => [[0,4, 0,0, 2,4, 2,0]],
        'O' => [[0,0, 2,0, 2,4, 0,4, 0,0]],
        'P' => [[0,4, 0,0, 2,0, 2,2, 0,2]],
        'R' => [[0,4, 0,0, 2,0, 2,2, 0,2, 2,4]],
        'S' => [[2,0, 0,0, 0,2, 2,2, 2,4, 0,4]],
        'T' => [[0,0, 2,0], [1,0, 1,4]],
        'U' => [[0,0, 0,4, 2,4, 2,0]],
        'W' => [[0,0, 0,4, 1,2, 2,4, 2,0]]
    };

    private var _background;
    private var _s = 1.0;
    private var _ox = 0.0;
    private var _oy = 0.0;
    private var _sleeping = false;

    function initialize() {
        WatchFace.initialize();
    }

    function onLayout(dc as Dc) as Void {
        var w = dc.getWidth();
        var h = dc.getHeight();
        if (System.getDeviceSettings().screenShape == System.SCREEN_SHAPE_ROUND) {
            _s = w / 450.0;
        } else {
            var sx = w / 320.0;
            var sy = h / 360.0;
            _s = sx < sy ? sx : sy;
        }
        _ox = w / 2.0 - 160 * _s;
        _oy = h / 2.0 - 180 * _s;
        _background = WatchUi.loadResource(Rez.Drawables.Background);
    }

    function onEnterSleep() as Void {
        _sleeping = true;
        WatchUi.requestUpdate();
    }

    function onExitSleep() as Void {
        _sleeping = false;
        WatchUi.requestUpdate();
    }

    function onUpdate(dc as Dc) as Void {
        if (dc has :setAntiAlias) {
            dc.setAntiAlias(true);
        }
        var clock = System.getClockTime();
        var settings = System.getDeviceSettings();

        if (_sleeping && (settings has :requiresBurnInProtection) && settings.requiresBurnInProtection) {
            drawAlwaysOn(dc, clock);
            return;
        }

        dc.drawBitmap(0, 0, _background);
        dc.setColor(INK, Graphics.COLOR_TRANSPARENT);

        var date = Time.Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        drawWord(dc, DAYS[date.day_of_week - 1], 34, 139, 20, 34, 26, 3.5);
        drawDate(dc, date.month.format("%d") + "-" + date.day.format("%d"));

        var hour = clock.hour;
        if (!settings.is24Hour) {
            drawWord(dc, hour < 12 ? "AM" : "PM", 38, 196, 9, 14, 14, 3);
            hour = hour % 12;
            if (hour == 0) { hour = 12; }
        }
        drawTime(dc, hour, clock.min, 191);

        // Seconds only tick while the watch is awake.
        if (!_sleeping) {
            drawDigit(dc, clock.sec / 10, 248, 207, 19, 32);
            drawDigit(dc, clock.sec % 10, 272, 207, 19, 32);
        }

        drawBattery(dc);
    }

    // AMOLED low-power mode: dim time only, shifted each minute to avoid burn-in.
    private function drawAlwaysOn(dc as Dc, clock) as Void {
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        dc.setColor(0x808080, Graphics.COLOR_TRANSPARENT);
        var hour = clock.hour;
        if (!System.getDeviceSettings().is24Hour) {
            hour = hour % 12;
            if (hour == 0) { hour = 12; }
        }
        drawTime(dc, hour, clock.min, 130 + (clock.min % 5) * 20);
    }

    private function drawTime(dc as Dc, hour, min, y) as Void {
        if (hour >= 10) {
            drawDigit(dc, hour / 10, 90, y, 29, 48);
        }
        drawDigit(dc, hour % 10, 125, y, 29, 48);
        fillBox(dc, 162, y + 13, 7, 7);
        fillBox(dc, 162, y + 31, 7, 7);
        drawDigit(dc, min / 10, 177, y, 29, 48);
        drawDigit(dc, min % 10, 212, y, 29, 48);
    }

    // Right-aligned so it ends where the time does.
    private function drawDate(dc as Dc, text as String) as Void {
        var chars = text.toCharArray();
        var width = -5;
        for (var i = 0; i < chars.size(); i++) {
            width += chars[i] == '-' ? 19 : 25;
        }
        var x = 238 - width;
        for (var i = 0; i < chars.size(); i++) {
            if (chars[i] == '-') {
                fillBox(dc, x + 1, 155, 12, 5);
                x += 19;
            } else {
                drawDigit(dc, chars[i].toNumber() - 48, x, 137, 20, 38);
                x += 25;
            }
        }
    }

    private function drawWord(dc as Dc, word as String, x, y, w, h, step, pen) as Void {
        var chars = word.toCharArray();
        dc.setPenWidth(px(pen));
        for (var i = 0; i < chars.size(); i++) {
            var strokes = LETTERS[chars[i]];
            for (var j = 0; j < strokes.size(); j++) {
                var p = strokes[j];
                for (var k = 0; k < p.size() - 2; k += 2) {
                    dc.drawLine(
                        sx(x + i * step + p[k] * w / 2.0), sy(y + p[k + 1] * h / 4.0),
                        sx(x + i * step + p[k + 2] * w / 2.0), sy(y + p[k + 3] * h / 4.0));
                }
            }
        }
        dc.setPenWidth(1);
    }

    private function drawDigit(dc as Dc, n, x, y, w, h) as Void {
        var t = h * 0.13;
        var m = h / 2.0;
        var b = SEGMENTS[n];
        var left = x + t / 2;
        var right = x + w - t / 2;
        if (b & 1) { hBar(dc, x, w, y + t / 2, t); }
        if (b & 2) { vBar(dc, right, y + t / 4, y + m, t); }
        if (b & 4) { vBar(dc, right, y + m, y + h - t / 4, t); }
        if (b & 8) { hBar(dc, x, w, y + h - t / 2, t); }
        if (b & 16) { vBar(dc, left, y + m, y + h - t / 4, t); }
        if (b & 32) { vBar(dc, left, y + t / 4, y + m, t); }
        if (b & 64) { hBar(dc, x, w, y + m, t); }
    }

    private function hBar(dc as Dc, x, w, cy, t) as Void {
        var a = x + 1;
        var z = x + w - 1;
        dc.fillPolygon([
            pt(a, cy), pt(a + t / 2, cy - t / 2), pt(z - t / 2, cy - t / 2),
            pt(z, cy), pt(z - t / 2, cy + t / 2), pt(a + t / 2, cy + t / 2)]);
    }

    private function vBar(dc as Dc, cx, y0, y1, t) as Void {
        var a = y0 + 1;
        var z = y1 - 1;
        dc.fillPolygon([
            pt(cx, a), pt(cx + t / 2, a + t / 2), pt(cx + t / 2, z - t / 2),
            pt(cx, z), pt(cx - t / 2, z - t / 2), pt(cx - t / 2, a + t / 2)]);
    }

    private function drawBattery(dc as Dc) as Void {
        var level = System.getSystemStats().battery.toNumber();
        drawPercent(dc, level);

        dc.setPenWidth(px(2.5));
        dc.drawRoundedRectangle(sx(246), sy(173), px(40), px(19), px(4));
        dc.setPenWidth(1);
        fillBox(dc, 286, 178, 5, 9);

        var bars = (level + 10) / 20;
        for (var i = 0; i < bars; i++) {
            fillBox(dc, 250 + i * 7, 177, 5, 11);
        }
    }

    // Small digits and a "%" sign, right-aligned above the battery icon.
    private function drawPercent(dc as Dc, level) as Void {
        var x = 265;
        var n = level;
        do {
            drawDigit(dc, n % 10, x, 146, 10, 18);
            n /= 10;
            x -= 13;
        } while (n > 0);
        dc.setPenWidth(px(2));
        dc.drawLine(sx(279), sy(163), sx(290), sy(147));
        dc.setPenWidth(1);
        fillBox(dc, 278, 147, 4, 4);
        fillBox(dc, 287, 159, 4, 4);
    }

    private function fillBox(dc as Dc, x, y, w, h) as Void {
        dc.fillRectangle(sx(x), sy(y), px(w), px(h));
    }

    private function sx(x) {
        return (_ox + x * _s + 0.5).toNumber();
    }

    private function sy(y) {
        return (_oy + y * _s + 0.5).toNumber();
    }

    private function px(v) {
        var n = (v * _s + 0.5).toNumber();
        return n < 1 ? 1 : n;
    }

    private function pt(x, y) {
        return [sx(x), sy(y)];
    }
}
