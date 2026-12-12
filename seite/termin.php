<?php
// Liefert Datum/Uhrzeit/Zusagefrist nur für gültige Gast-Links
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
$DATA = __DIR__ . '/admin/daten-0cd1fdf79bd0e68c';
$t = (string)($_GET['t'] ?? '');
$links = @include $DATA . '/links.php';
if (!is_array($links) || $t === '' || !in_array($t, $links, true)) { http_response_code(404); echo '{}'; exit; }
$ev = is_file($DATA . '/termin.php') ? (include $DATA . '/termin.php') : [];
if (!is_array($ev)) $ev = [];
$W = ['Sonntag','Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag'];
$M = ['','Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember'];
function de(string $d, array $W, array $M): string { $x = DateTime::createFromFormat('!Y-m-d', $d); return $x ? $W[(int)$x->format('w')] . ', ' . $x->format('j') . '. ' . $M[(int)$x->format('n')] . ' ' . $x->format('Y') : ''; }
$out = [];
if (!empty($ev['datum'])) $out['datum'] = de($ev['datum'], $W, $M);
if (!empty($ev['uhrzeit']) && preg_match('/^\d{2}:\d{2}$/', $ev['uhrzeit'])) $out['uhrzeit'] = $ev['uhrzeit'] . ' Uhr';
if (!empty($ev['rsvp'])) { $r = de($ev['rsvp'], $W, $M); if ($r) $out['rsvp'] = 'bitte bis ' . $r; }
echo json_encode($out, JSON_UNESCAPED_UNICODE);
