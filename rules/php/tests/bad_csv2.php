<?php
$out = fopen('php://output', 'w');
$res = mysqli_query($db, "SELECT * FROM orders");
while ($row = mysqli_fetch_assoc($res)) {
    // expect: php.injection.csv-formula
    fputcsv($out, $row);
}
