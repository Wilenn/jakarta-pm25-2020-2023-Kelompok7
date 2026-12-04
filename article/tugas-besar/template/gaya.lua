-- Div bergaya: LaTeX -> environment bernama sama; DOCX -> custom-style.
local map = {judulid='Judul ID', juduen='Judul EN', penulis='Penulis', afiliasi='Afiliasi',
  abstrak='Abstrak', abstrakit='Abstrak Italic', tengah='Tengah', pustaka='Daftar Pustaka',
  tanpaindent='Tanpa Indent'}
function Div(el)
  for _, c in ipairs(el.classes) do
    if map[c] then
      if FORMAT:match('latex') then
        table.insert(el.content, 1, pandoc.RawBlock('latex', '\\begin{'..c..'}'))
        table.insert(el.content, pandoc.RawBlock('latex', '\\end{'..c..'}'))
        return el.content
      elseif FORMAT:match('docx') then
        el.attributes['custom-style'] = map[c]
        return el
      end
    end
  end
end
