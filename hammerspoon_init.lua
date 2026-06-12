--[[
  Screenshot → Temp_images watcher
  -------------------------------------------------------------------
  Workflow:
    1. macOS saves screenshots to ~/Temp_images   (set via shell)
    2. When a new image lands in that folder:
         - The image bytes are placed on the clipboard
         - The file path is remembered
    3. Hotkeys:
         Cmd + V              -> pastes the IMAGE (system paste)
         Cmd + Shift + V      -> pastes the file PATH as plain text
         Cmd + Alt  + R       -> reload this config
  -------------------------------------------------------------------
]]

local WATCH_DIR = os.getenv("HOME") .. "/Temp_images"
local IMG_EXT   = { png = true, jpg = true, jpeg = true, gif = true,
                    tiff = true, bmp = true, heic = true }

local lastScreenshotPath = nil

-- ---------- helpers ---------------------------------------------------------

local function isImage(path)
  local ext = path:match("%.([^%.]+)$")
  if not ext then return false end
  return IMG_EXT[ext:lower()] == true
end

local function copyImageToClipboard(path)
  local img = hs.image.imageFromPath(path)
  if not img then
    print("[screenshot-watcher] could not read image: " .. tostring(path))
    return false
  end
  hs.pasteboard.writeObjects(img)
  return true
end

-- Fallback: newest image file currently in WATCH_DIR
local function newestImageInWatchDir()
  local newest, newestMTime
  for file in hs.fs.dir(WATCH_DIR) do
    if file ~= "." and file ~= ".." then
      local full = WATCH_DIR .. "/" .. file
      local attr = hs.fs.attributes(full)
      if attr and attr.mode == "file" and isImage(full) then
        if not newestMTime or attr.modification > newestMTime then
          newest, newestMTime = full, attr.modification
        end
      end
    end
  end
  return newest
end

-- ---------- folder watcher --------------------------------------------------

local watcher = hs.pathwatcher.new(WATCH_DIR, function(paths, flagTables)
  for i, path in ipairs(paths) do
    local attr = hs.fs.attributes(path)
    if attr and attr.mode == "file" and isImage(path) then
      hs.timer.doAfter(0.25, function()
        if hs.fs.attributes(path) and copyImageToClipboard(path) then
          lastScreenshotPath = path
          print("[screenshot-watcher] cached: " .. path)
          hs.alert.show("Screenshot ready  ·  Cmd+V image  ·  Cmd+Shift+V path", 1.2)
        end
      end)
    end
  end
end):start()

-- ---------- hotkeys ---------------------------------------------------------

-- Cmd+Shift+V → paste the file path
hs.hotkey.bind({ "cmd", "shift" }, "v", function()
  local p = lastScreenshotPath or newestImageInWatchDir()
  if not p then
    hs.alert.show("No screenshot found in " .. WATCH_DIR)
    return
  end
  lastScreenshotPath = p
  hs.pasteboard.setContents(p)
  hs.eventtap.keyStroke({ "cmd" }, "v", 0)
end)

-- Cmd+Alt+R → reload Hammerspoon config (handy while iterating)
hs.hotkey.bind({ "cmd", "alt" }, "r", function()
  hs.reload()
end)

-- Pre-populate from the newest existing image so Cmd+Shift+V works immediately
lastScreenshotPath = newestImageInWatchDir()
if lastScreenshotPath then
  print("[screenshot-watcher] pre-cached: " .. lastScreenshotPath)
end

hs.alert.show("Screenshot watcher loaded  ·  " .. WATCH_DIR, 1.5)
