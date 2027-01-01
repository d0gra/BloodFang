<?php
$last = $_SESSION['last_id'];
$last++;
// expect: php.session.predictable-id
setcookie("dvwaSession", $last);
