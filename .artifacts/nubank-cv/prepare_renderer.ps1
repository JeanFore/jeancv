$ErrorActionPreference = 'Stop'
$renderCache = Join-Path $env:TEMP 'codex-docx-render'
$installerReader = New-Object -ComObject WindowsInstaller.Installer
$database = $installerReader.OpenDatabase((Join-Path $renderCache 'LibreOffice.msi'), 0)
function Read-MsiRows($query, $fields) {
    $view = $database.OpenView($query)
    $null = $view.Execute()
    while ($record = $view.Fetch()) {
        $row = @()
        for ($i = 1; $i -le $fields; $i++) { $row += $record.StringData($i) }
        ,$row
    }
    $null = $view.Close()
}
$directories = @{}
Read-MsiRows 'SELECT `Directory`, `Directory_Parent`, `DefaultDir` FROM `Directory`' 3 | ForEach-Object { $directories[$_[0]] = @($_[1], $_[2]) }
$components = @{}
Read-MsiRows 'SELECT `Component`, `Directory_` FROM `Component`' 2 | ForEach-Object { $components[$_[0]] = $_[1] }
$renderRoot = Join-Path $renderCache 'renderer'
$resolved = @{ 'TARGETDIR' = $renderRoot }
function Resolve-Directory($key) {
    if ($resolved.ContainsKey($key)) { return $resolved[$key] }
    $entry = $directories[$key]
    if (!$entry) { return $renderRoot }
    $parent = Resolve-Directory $entry[0]
    $leaf = ($entry[1] -split ':')[0]
    $leaf = ($leaf -split '\|')[-1]
    $path = if ($leaf -eq '.') { $parent } else { Join-Path $parent $leaf }
    $resolved[$key] = $path
    return $path
}
$copied = 0
Read-MsiRows 'SELECT `File`, `Component_`, `FileName` FROM `File`' 3 | ForEach-Object {
    $source = Join-Path (Join-Path $renderCache 'raw') $_[0]
    if (Test-Path -LiteralPath $source) {
        $directory = Resolve-Directory $components[$_[1]]
        $filename = ($_[2] -split '\|')[-1]
        $destination = [IO.Path]::GetFullPath((Join-Path $directory $filename))
        if (!$destination.StartsWith([IO.Path]::GetFullPath($renderRoot) + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Archive path outside render directory' }
        [IO.Directory]::CreateDirectory($directory) | Out-Null
        [IO.File]::Copy($source, $destination, $true)
        $copied++
    }
}
Write-Output "Prepared $copied files without installing software"
Get-ChildItem -LiteralPath $renderRoot -Recurse -Filter soffice.exe | Select-Object -ExpandProperty FullName
