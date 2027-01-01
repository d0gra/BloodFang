<?php
$target = "uploads/" . basename($_FILES['file']['name']);
// expect: php.upload.unrestricted
move_uploaded_file($_FILES['file']['tmp_name'], $target);
