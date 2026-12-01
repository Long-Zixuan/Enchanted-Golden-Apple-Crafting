# ============================================================
#  build.ps1 —— 打包基岩版模组 (.mcaddon)
#
#  用法：在项目根目录运行    .\build.ps1
#  产物：dist\Enchanted_Golden_Apple_Crafting_v<版本>.mcaddon
#
#  .mcaddon 本质是一个 zip，内部直接包含行为包(BP)和资源包(RP)两个文件夹。
# ============================================================
$ErrorActionPreference = "Stop"

# 项目根目录（即本脚本所在目录）
$Root = $PSScriptRoot
if ([string]::IsNullOrEmpty($Root)) { $Root = Split-Path -Parent $MyInvocation.MyCommand.Path }
$BpName = "Enchanted_Golden_Apple_Crafting_BP"
$RpName = "Enchanted_Golden_Apple_Crafting_RP"
$Dist   = Join-Path $Root "dist"

$BpDir = Join-Path $Root $BpName
$RpDir = Join-Path $Root $RpName

# 1) 校验两个包目录都存在
if (-not (Test-Path -LiteralPath $BpDir)) { throw "缺少行为包目录：$BpDir" }
if (-not (Test-Path -LiteralPath $RpDir)) { throw "缺少资源包目录：$RpDir" }

# 2) 从行为包 manifest.json 读取版本号（header.version 数组拼成 x.y.z）
$manifestPath = Join-Path $BpDir "manifest.json"
$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
$version  = ($manifest.header.version) -join "."
$outName  = "Enchanted_Golden_Apple_Crafting_v${version}.mcaddon"

# 3) 清理并准备输出目录
if (Test-Path -LiteralPath $Dist) { Remove-Item -LiteralPath $Dist -Recurse -Force }
New-Item -ItemType Directory -Path $Dist -Force | Out-Null

# 4) 打包：zip 两个包目录（.mcaddon 本质是 zip，压缩后改名）
$tmpZip = Join-Path $Dist "_tmp.zip"
$out    = Join-Path $Dist $outName
Compress-Archive -Path $BpDir, $RpDir -DestinationPath $tmpZip -CompressionLevel Optimal
Rename-Item -LiteralPath $tmpZip -NewName $outName

# 5) 输出结果
$sizeKB = [math]::Round((Get-Item -LiteralPath $out).Length / 1KB, 1)
Write-Host ""
Write-Host ("打包完成：{0}  ({1} KB)" -f $out, $sizeKB) -ForegroundColor Green
