-- Filtro de pandoc para la exportación a Word de la memoria.
-- Convierte los marcadores del preprocesado en elementos de Word.

local salto = pandoc.RawBlock('openxml', '<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

local indice = pandoc.RawBlock('openxml', table.concat({
  '<w:p><w:pPr><w:pStyle w:val="TOCHeading"/></w:pPr><w:r><w:t>Índice general</w:t></w:r></w:p>',
  '<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>',
  '<w:r><w:instrText xml:space="preserve">TOC \\o "1-3" \\h \\z \\u</w:instrText></w:r>',
  '<w:r><w:fldChar w:fldCharType="separate"/></w:r>',
  '<w:r><w:t>Para mostrar el índice, haga clic derecho aquí y elija Actualizar campo.</w:t></w:r>',
  '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>'
}))

local function texto(b)
  if b.t == 'Para' or b.t == 'Plain' then
    return pandoc.utils.stringify(b)
  end
  return nil
end

local function sin_marcador(b)
  local inl = pandoc.List(b.content)
  inl:remove(1)
  if #inl > 0 and inl[1].t == 'Space' then inl:remove(1) end
  return inl
end

function Pandoc(doc)
  local salida = pandoc.List()
  local en_portada = false
  local portada = pandoc.List()
  for _, b in ipairs(doc.blocks) do
    local s = texto(b)
    if s == 'ZZPORTADAINIZZ' then
      en_portada = true
    elseif s == 'ZZPORTADAFINZZ' then
      en_portada = false
      salida:insert(pandoc.Div(portada, {['custom-style'] = 'Portada'}))
    elseif en_portada then
      portada:insert(b)
    elseif s == 'ZZSALTOZZ' then
      salida:insert(salto)
    elseif s == 'ZZARABIGOSZZ' then
      -- El ajuste final lo sustituye por el cambio de sección.
      salida:insert(pandoc.RawBlock('openxml', '<w:p><w:r><w:t>ZZARABIGOSZZ</w:t></w:r></w:p>'))
    elseif s == 'ZZAUTORIZACIONZZ' then
      local f = assert(io.open('build/word-src/autorizacion.xml', 'r'))
      salida:insert(pandoc.RawBlock('openxml', f:read('a')))
      f:close()
    elseif s == 'ZZTOCZZ' then
      salida:insert(indice)
    elseif s == 'ZZREFSZZ' then
      salida:insert(pandoc.Div({}, {id = 'refs'}))
    elseif s and s:match('^ZZSINTOC') then
      salida:insert(pandoc.Div({pandoc.Para(sin_marcador(b))}, {['custom-style'] = 'TOC Heading'}))
    elseif s and s:match('^ZZENTRADA') then
      salida:insert(pandoc.Div({pandoc.Para(sin_marcador(b))}, {['custom-style'] = 'Entrada de lista'}))
    elseif s and s:match('^ZZLEYENDA') then
      local estilo = s:match('^ZZLEYENDA%s+Fuente:') and 'Fuente' or 'Leyenda de código'
      salida:insert(pandoc.Div({pandoc.Para(sin_marcador(b))}, {['custom-style'] = estilo}))
    elseif s and s:match('^ZZ') then
      io.stderr:write('Marcador sin tratar: ' .. s .. '\n')
    else
      salida:insert(b)
    end
  end
  doc.blocks = salida
  return doc
end

function Figure(f)
  -- Pandoc reparte en celdas una figura con varias imágenes y las reduce; aquí se apilan como en el PDF.
  local imagenes = 0
  f:walk({Image = function() imagenes = imagenes + 1 end})
  if imagenes < 2 then return nil end
  local salida = pandoc.List()
  for _, b in ipairs(f.content) do
    salida:insert(pandoc.Div({b}, {['custom-style'] = 'Captioned Figure'}))
  end
  salida:insert(pandoc.Div(f.caption.long, {['custom-style'] = 'Image Caption'}))
  return pandoc.Div(salida, pandoc.Attr(f.identifier))
end

function Header(h)
  -- En la clase report solo se numeran capítulos, secciones y subsecciones.
  if h.level >= 4 then h.classes:insert('unnumbered') end
  return h
end

function Strong(s)
  local t = pandoc.utils.stringify(s)
  if t:match('^%[Pendiente:') then
    return pandoc.Span(s.content, {['custom-style'] = 'Pendiente'})
  end
end
