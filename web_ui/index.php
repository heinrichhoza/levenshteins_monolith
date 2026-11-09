<?php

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
  $title = ''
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
    <div class="leftnav">
      <a href="index.php">home</a>
      <a href="words.php">words</a>
      <a href="phrases.php">phrases</a>
    </div>
    <div class="content">
<?php include("content/$page.php") ?>
    </div>
  </body>
</html>