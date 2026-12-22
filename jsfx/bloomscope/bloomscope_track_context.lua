-- @noindex
-- Optional Main action: publish only the selected track's name to one BloomScope.
-- No sampler introspection, startup hook, MIDI/audio edits or device changes.
reaper.set_action_options(1)
local BASE, SLOTS, STRIDE = 65536, 64, 320
local project = reaper.EnumProjects(-1)
local track = reaper.GetSelectedTrack(project, 0)
if not track or reaper.CountSelectedTracks(project) ~= 1 then
  reaper.ShowMessageBox('Select exactly one track containing one BloomScope.', 'BloomScope track context', 0)
  return
end
local fx
for i = 0, reaper.TrackFX_GetCount(track) - 1 do
  local _, name = reaper.TrackFX_GetParamName(track, i, 17)
  if name == 'Track context token' then
    if fx then
      reaper.ShowMessageBox('Select a track containing only one context-capable BloomScope.', 'BloomScope track context', 0)
      return
    end
    fx = i
  end
end
if fx == nil then return end
reaper.gmem_attach('BloomScope_Loop_v1')
local now = reaper.time_precise()
local old = math.floor(reaper.TrackFX_GetParam(track, fx, 17))
if old > 0 then
  local b = BASE + (old % SLOTS) * STRIDE
  if reaper.gmem_read(b) == old and now - reaper.gmem_read(b + 3) < 2 then return end
end
local slot
for i = 0, SLOTS - 1 do
  local b = BASE + i * STRIDE
  if reaper.gmem_read(b) == 0 or now - reaper.gmem_read(b + 3) >= 2 then slot = i; break end
end
if not slot then return end
local token = math.random(1, 16000000) * SLOTS + slot
local base = BASE + slot * STRIDE
local guid = reaper.TrackFX_GetFXGUID(track, fx)
local nonce
reaper.gmem_write(base, token)
reaper.gmem_write(base + 4, 0)
reaper.TrackFX_SetParam(track, fx, 17, token)
reaper.atexit(function()
  reaper.gmem_attach('BloomScope_Loop_v1')
  if reaper.gmem_read(base) == token then reaper.gmem_write(base + 3, 0) end
end)
local function tick()
  reaper.gmem_attach('BloomScope_Loop_v1')
  if reaper.EnumProjects(-1) ~= project or not reaper.ValidatePtr2(project, track, 'MediaTrack*') then return end
  local index
  for i = 0, reaper.TrackFX_GetCount(track) - 1 do
    if reaper.TrackFX_GetFXGUID(track, i) == guid then index = i; break end
  end
  if not index or reaper.gmem_read(base) ~= token then return end
  if math.floor(reaper.TrackFX_GetParam(track, index, 17)) ~= token then return end
  local current = reaper.gmem_read(base + 4)
  if current > 0 and not nonce then nonce = current end
  if nonce and current ~= nonce then return end
  local _, name = reaper.GetTrackName(track)
  name = name:sub(1, 255)
  while #name > 0 and not utf8.len(name) do name = name:sub(1, -2) end
  local seq = math.floor(reaper.gmem_read(base + 1) / 2) * 2 + 1
  reaper.gmem_write(base + 1, seq)
  reaper.gmem_write(base + 2, #name)
  reaper.gmem_write(base + 3, reaper.time_precise())
  reaper.gmem_write(base + 5, nonce or 0)
  for i = 1, #name do reaper.gmem_write(base + 7 + i, name:byte(i)) end
  reaper.gmem_write(base + 1, seq + 1)
  reaper.defer(tick)
end
tick()
