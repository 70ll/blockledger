# Rebuild the ledger chest icon from the locally supplied Minecraft chest entity atlas.
# The source atlas is retained untouched. No drawing from the old handmade icon is used.
param(
    [string]$OutputPath = (Join-Path $PSScriptRoot '..\src\assets\blockledger\ledger\chest_icon.png'),
    [switch]$WithoutLatch
)

Add-Type -AssemblyName System.Drawing
$atlasPath = Join-Path $PSScriptRoot '..\src\assets\minecraft\textures\entity\chest\normal.png'
$atlas = [System.Drawing.Bitmap]::new($atlasPath)
$icon = [System.Drawing.Bitmap]::new(32, 32, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)

function Add-AtlasFace {
    param(
        [double[]]$TopLeft,
        [double[]]$TopRight,
        [double[]]$BottomLeft,
        [int[]]$SourceRect,
        [double]$Light = 1.0
    )

    $ax = $TopRight[0] - $TopLeft[0]
    $ay = $TopRight[1] - $TopLeft[1]
    $bx = $BottomLeft[0] - $TopLeft[0]
    $by = $BottomLeft[1] - $TopLeft[1]
    $det = $ax * $by - $ay * $bx

    for ($y = 0; $y -lt 32; $y++) {
        for ($x = 0; $x -lt 32; $x++) {
            $rx = $x + 0.5 - $TopLeft[0]
            $ry = $y + 0.5 - $TopLeft[1]
            $u = ($rx * $by - $ry * $bx) / $det
            $v = ($ry * $ax - $rx * $ay) / $det
            if ($u -lt 0 -or $u -ge 1 -or $v -lt 0 -or $v -ge 1) { continue }

            $sx = $SourceRect[0] + [Math]::Floor($u * $SourceRect[2])
            $sy = $SourceRect[1] + [Math]::Floor($v * $SourceRect[3])
            $pixel = $atlas.GetPixel($sx, $sy)
            if ($pixel.A -eq 0) { continue }
            $red = [int][Math]::Min(255, [Math]::Round($pixel.R * $Light))
            $green = [int][Math]::Min(255, [Math]::Round($pixel.G * $Light))
            $blue = [int][Math]::Min(255, [Math]::Round($pixel.B * $Light))
            $icon.SetPixel($x, $y, [System.Drawing.Color]::FromArgb($pixel.A, $red, $green, $blue))
        }
    }
}

try {
    # Body panels: x=14/28, y=33 in the original atlas.
    Add-AtlasFace -TopLeft @(16, 16) -TopRight @(30, 10) -BottomLeft @(16, 30) -SourceRect @(28, 33, 14, 10) -Light 0.77
    Add-AtlasFace -TopLeft @(2, 10) -TopRight @(16, 16) -BottomLeft @(2, 24) -SourceRect @(14, 33, 14, 10) -Light 1.12

    # Lid rim: the original chest's narrow four-pixel strips.
    Add-AtlasFace -TopLeft @(16, 13) -TopRight @(30, 8) -BottomLeft @(16, 18) -SourceRect @(28, 14, 14, 5) -Light 0.86
    Add-AtlasFace -TopLeft @(2, 8) -TopRight @(16, 13) -BottomLeft @(2, 13) -SourceRect @(14, 14, 14, 5) -Light 1.06

    # Lid top, sampled from the bright square of the entity atlas.
    Add-AtlasFace -TopLeft @(2, 8) -TopRight @(16, 13) -BottomLeft @(16, 2) -SourceRect @(28, 0, 14, 14) -Light 1.12

    # Close the pixel stair-step between the top and right rim with the atlas's dark seam.
    # Without this, the paper color shows through as pale marks resembling a second latch.
    $rim = $atlas.GetPixel(14, 14)
    foreach ($point in @(@(26, 8), @(27, 8), @(28, 8), @(24, 9), @(25, 9), @(22, 10), @(19, 11))) {
        $icon.SetPixel($point[0], $point[1], $rim)
    }

    # Player markup: a tall silver plate at the upper left face, a pale central
    # stripe, and short dark tabs that cross the lid seam. The tabs follow the
    # seam's one-pixel slope. Metal tones come from the original atlas; only
    # the brightest inner highlight is lightened.
    if (-not $WithoutLatch) {
        $shadow = $atlas.GetPixel(0, 1)
        $middle = $atlas.GetPixel(2, 0)
        $highlight = $atlas.GetPixel(1, 0)
        $core = [System.Drawing.Color]::FromArgb(255, 233, 233, 233)

        for ($y = 12; $y -le 19; $y++) {
            for ($x = 6; $x -le 11; $x++) {
                $icon.SetPixel($x, $y, $rim)
            }
            if ($y -ge 13 -and $y -le 18) {
                for ($x = 7; $x -le 10; $x++) {
                    $icon.SetPixel($x, $y, $shadow)
                }
                for ($x = 8; $x -le 9; $x++) {
                    $icon.SetPixel($x, $y, $middle)
                }
            }
            if ($y -ge 14 -and $y -le 18) {
                for ($x = 8; $x -le 9; $x++) {
                    $icon.SetPixel($x, $y, $highlight)
                }
                $icon.SetPixel(9, $y, $core)
            }
        }
        for ($x = 7; $x -le 10; $x++) { $icon.SetPixel($x, 12, $middle) }
        for ($x = 7; $x -le 10; $x++) { $icon.SetPixel($x, 20, $rim) }

        # The two dark tabs sit on the lid/body seam, as marked by the player.
        for ($x = 6; $x -le 7; $x++) { $icon.SetPixel($x, 14, $rim) }
        for ($x = 10; $x -le 11; $x++) { $icon.SetPixel($x, 15, $rim) }
    }

    $icon.Save($OutputPath, [System.Drawing.Imaging.ImageFormat]::Png)
}
finally {
    $icon.Dispose()
    $atlas.Dispose()
}
