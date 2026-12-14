<html>
<head>
   <script src="https://cdn.plot.ly/plotly-3.3.0.min.js" charset="utf-8"></script>
</head>
<body>
<h2>Raspberry Pi Temperature Local Data</h2>
<div id='chart_div'></div>
<?PHP
# Open local SQLite database
try {
   $db = new SQLite3('/home/pi/lab8/temperature.db');
}
catch (Exception $exception) {
  echo '<p>There was an error connecting to the database!</p>';
}
?>

<script>
var data = [{
   x: [
<?PHP
     # Use PHP to query database and build JavaScript array
     $query = 'SELECT * FROM temperaturedata ORDER BY datetime';
     $result = $db->query($query) or die('Query failed');
     while ($row = $result->fetchArray()) {
        echo "    '" . $row['datetime'] . "',\n";
     }
?>
   ],
   y: [
<?PHP       
     while ($row = $result->fetchArray()) {
        echo "    " . $row['temperature'] . ",\n";
     }
?>
   ],
   type: 'scatter'
}];

var layout = {
    xaxis: { title: {text 'Add appropriate x axis label here'} },
    yaxis: { title: {text 'Add appropriate y axis label here'} }
};

Plotly.newPlot('chart_div', data, layout );
</script>
</body>
</html>
