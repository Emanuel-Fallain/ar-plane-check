# AR Plane Check

AR Plane Check checks whether four sampled corners form an approximately rectangular surface for placing AR objects. It reports how far the third corner lies from the plane of the other three, the largest deviation from a right angle, and the largest relative difference between opposite edge lengths.

Use Python 3.9 or later. No dependencies are required.

```sh
python3 ar_plane_check.py example.json
```

Supply a JSON array of four `[x, y, z]` coordinates in meters. Use points from the same coordinate space and order them around the perimeter, clockwise or counterclockwise. You can also pipe the JSON into standard input.

```sh
python3 ar_plane_check.py --plane-tolerance 0.01 --angle-tolerance 3 example.json
```

The defaults allow 2 cm of plane deviation, 5 degrees of angular error, and a 5% difference between opposite edge lengths. The script prints JSON. The exit code is `0` when all measurements pass, `1` when any measurement is outside tolerance, or `2` for invalid input. In PowerShell, use `python` if your Python installation uses that command.

This check expects four corners of a rectangular placement region. AR plane boundaries can be irregular, and the tool does not extract corners, correct tracking drift, or place objects in Unity.

Released under the [MIT License](LICENSE).
