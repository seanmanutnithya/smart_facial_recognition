String _two(int n) => n.toString().padLeft(2, '0');

/// 08:03  (or a dash when there is no time)
String hm(DateTime? t) => t == null ? '—' : '${_two(t.hour)}:${_two(t.minute)}';

/// 08:03:12
String hms(DateTime? t) => t == null ? '—' : '${hm(t)}:${_two(t.second)}';

/// 30 Nov
String dm(DateTime d) {
  const m = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  return '${d.day} ${m[d.month - 1]}';
}

/// 5 Dec 2026
String fullDate(DateTime d) => '${dm(d)} ${d.year}';

/// 0.93 -> 93%
String pct(double v) => '${(v * 100).round()}%';
