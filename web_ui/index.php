<?php
header('Content-Type: text/html; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PATCH, PUT, DELETE, OPTIONS, get, post, patch, put, delete, options');

if (!isset($page))
{
  $page = 'home';
}

if (isset($title))
{
  $title = "$title - ";
}
else
{
  $title = '';
}

?>
<html>
  <head>
    <title>
      <?=$title?>Levenshtein's monolith
    </title>
    <link rel="stylesheet" type="text/css" href="css.css" />
  </head>
  <body>
    <div id="left_nav">
      <a href="index.php">home</a><br />
      <a href="words.php">words</a><br />
      <a href="phrases.php">phrases</a><br />
      <a href="jobs.php">jobs</a>
    </div>
    <div id="content_wrapper">
      <div id="message"></div>
      <div id="content">
<?php
include("content/$page.php");
echo "\n";
?>
      </div>
    </div>
  </body>
</html>