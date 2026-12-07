// ---------------------------------------------------------------
// Sentinel-2 match-up extraction for river water quality (Padma, Rajshahi)
// Paste into the Google Earth Engine Code Editor.
//
// 1) Upload your sample points as an Asset (CSV -> Table) with columns:
//    id, date (YYYY-MM-DD), lat, lon, turb_ntu, tss_mgl, [chla_ugl]
//    (Use "Assets > New > Table upload", set lon/lat columns.)
// 2) Replace the asset path below, click Run, then run the Export task.
// ---------------------------------------------------------------

var points = ee.FeatureCollection('users/YOUR_USERNAME/padma_samples'); // <-- change
var WINDOW_DAYS = 2;   // max +/- days between sampling and satellite overpass
var BUFFER_M = 30;     // 3x3 pixel neighbourhood at 10 m

var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 60));

// Mask cloud, shadow, cirrus, saturated pixels using the Scene Classification Layer
function prep(img) {
  var scl = img.select('SCL');
  var bad = scl.eq(1).or(scl.eq(3)).or(scl.eq(8))
              .or(scl.eq(9)).or(scl.eq(10)).or(scl.eq(11));
  var refl = img.select(['B2', 'B3', 'B4', 'B5', 'B6', 'B8', 'B11'])
                .divide(10000);
  var b3 = refl.select('B3'), b4 = refl.select('B4'),
      b5 = refl.select('B5'), b11 = refl.select('B11');
  var mndwi = b3.subtract(b11).divide(b3.add(b11)).rename('mndwi');
  var ndti  = b4.subtract(b3).divide(b4.add(b3)).rename('ndti');   // turbidity index
  var ndci  = b5.subtract(b4).divide(b5.add(b4)).rename('ndci');   // chlorophyll index
  return refl.addBands([mndwi, ndti, ndci])
             .updateMask(bad.not())
             .updateMask(mndwi.gt(0))          // keep water pixels only
             .copyProperties(img, ['system:time_start']);
}

function extract(f, col, d) {
  var withDt = col.map(function (i) {
    return i.set('dt', ee.Number(i.date().difference(d, 'day')).abs());
  });
  var img = ee.Image(withDt.sort('dt').first());
  var vals = img.reduceRegion({
    reducer: ee.Reducer.mean(),
    geometry: f.geometry().buffer(BUFFER_M),
    scale: 10,
    maxPixels: 1e6
  });
  return f.set(vals).set('s2_found', 1).set('dt_days', img.get('dt'));
}

var matched = points.map(function (f) {
  var d = ee.Date(f.get('date'));
  var col = s2.filterBounds(f.geometry())
              .filterDate(d.advance(-WINDOW_DAYS, 'day'),
                          d.advance(WINDOW_DAYS + 1, 'day'))
              .map(prep);
  return ee.Feature(ee.Algorithms.If(
    col.size().gt(0),
    extract(f, col, d),
    f.set('s2_found', 0)
  ));
});

print('Match-ups found:', matched.filter(ee.Filter.eq('s2_found', 1)).size());
print('Preview:', matched.limit(5));

Export.table.toDrive({
  collection: matched,
  description: 'padma_s2_matchups',
  fileFormat: 'CSV'
});
