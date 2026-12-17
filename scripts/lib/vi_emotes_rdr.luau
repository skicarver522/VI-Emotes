local emotes = {}
for _, part in ipairs({ require("vi_emotes_rdr_part1"), require("vi_emotes_rdr_part2"), require("vi_emotes_rdr_part3") }) do
    for _, emote in ipairs(part) do table.insert(emotes, emote) end
end
return emotes
