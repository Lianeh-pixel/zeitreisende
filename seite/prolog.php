<?php
declare(strict_types=1);
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
$DATA = __DIR__ . '/admin/daten-0cd1fdf79bd0e68c';
$t = (string)($_GET['t'] ?? '');
$links = @include $DATA . '/links.php';
if (!is_array($links) || $t === '' || !preg_match('/^[A-Za-z0-9]{8,32}$/', $t) || !in_array($t, $links, true)) { http_response_code(404); exit; }
$ev = is_file($DATA . '/termin.php') ? (include $DATA . '/termin.php') : [];
$open = false;
if (is_array($ev) && !empty($ev['datum'])) { $today = (new DateTime('now', new DateTimeZone('Europe/Berlin')))->format('Y-m-d'); $vt = DateTime::createFromFormat('!Y-m-d', (string)$ev['datum'], new DateTimeZone('Europe/Berlin')); $open = $vt ? $today >= $vt->modify('-1 day')->format('Y-m-d') : false; }
if (!$open && isset($_COOKIE['gdz_tl'])) { $tk = @include $DATA . '/tl-geheim.php'; if (is_string($tk) && hash_equals(hash_hmac('sha256', 'timelord', $tk), (string)$_COOKIE['gdz_tl'])) $open = true; }
if (isset($_GET['check'])) { header('Content-Type: application/json; charset=utf-8'); $o = ['open' => $open]; if (!$open && is_array($ev) && !empty($ev['datum']) && preg_match('/^\d{4}-\d{2}-\d{2}$/', $ev['datum'])) { $o['ab'] = (new DateTime($ev['datum'] . ' 00:00:00', new DateTimeZone('Europe/Berlin')))->modify('-1 day')->getTimestamp() * 1000; $o['jetzt'] = (int)round(microtime(true) * 1000); } echo json_encode($o); exit; }
$f = $DATA . '/prolog/' . $t . '.html';
if (!$open || !is_file($f)) { http_response_code(403); exit; }
header('Content-Type: text/html; charset=utf-8');
readfile($f);
