# 2300 W Cullom - SketchUp 2025 native geometry extractor
# Run in SketchUp 2025 Ruby Console after opening the exact Nov 25 SKP:
# load 'E:/Claude/3D-Model-Workflow/output/cullom_blender_20261125/delivery_R35/source/SketchUp_2027_Working_Copy/extract_cullom_sketchup_2025.rb'
require 'json'
require 'digest'

module CullomR35SketchUp2027Extractor
  extend self
  OUT_DIR = 'E:/Claude/3D-Model-Workflow/output/cullom_blender_20261125/delivery_R35/source/SketchUp_2027_Working_Copy'
  FT = 1.0 / 12.0

  def xyz(point, tr)
    p = point.transform(tr)
    [p.x * FT, p.y * FT, p.z * FT]
  end

  def bbox_points(points)
    return nil if points.empty?
    3.times.map { |i| [points.map { |p| p[i] }.min, points.map { |p| p[i] }.max] }
  end

  def entity_name(entity)
    if entity.respond_to?(:name) && !entity.name.to_s.empty?
      entity.name.to_s
    elsif entity.respond_to?(:definition) && entity.definition
      entity.definition.name.to_s
    else
      entity.typename
    end
  rescue
    entity.typename
  end

  def tag_name(entity)
    entity.respond_to?(:layer) && entity.layer ? entity.layer.name.to_s : 'Untagged'
  rescue
    'Untagged'
  end

  def material_name(mat)
    mat ? mat.name.to_s : nil
  rescue
    nil
  end

  def collect(model)
    records = []
    faces = []
    edges = []
    instances = []
    definition_seen = {}
    counts = Hash.new(0)
    materials = {}
    tags = {}
    level_candidates = []

    walk = lambda do |entities, tr, path, depth|
      entities.each do |e|
        counts[e.typename] += 1
        tags[tag_name(e)] = true
        if e.respond_to?(:material) && e.material
          materials[e.material.name.to_s] = true
        end
        if e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance)
          name = entity_name(e)
          tag = tag_name(e)
          etr = tr * e.transformation
          definition = e.definition
          key = definition ? definition.object_id : e.object_id
          # Bounds of each instance are calculated from definition vertices transformed into world coordinates.
          local_pts = []
          if definition && !definition_seen[[key, etr.to_a]]
            definition_seen[[key, etr.to_a]] = true
          end
          rec = {
            'type' => e.typename, 'name' => name, 'tag' => tag,
            'path' => path + [name], 'depth' => depth,
            'persistent_id' => (e.persistent_id rescue nil),
            'definition_name' => (definition.name.to_s rescue nil),
            'transformation' => etr.to_a,
            'hidden' => (e.hidden? rescue false),
            'locked' => (e.locked? rescue false),
            'material' => material_name(e.material),
            'definition_guid' => (definition.guid rescue nil)
          }
          rec['definition_entity_count'] = (definition.entities.length rescue nil)
          records << rec
          instances << rec
          if definition
            walk.call(definition.entities, etr, path + [name], depth + 1)
          end
        elsif e.is_a?(Sketchup::Face)
          verts = e.vertices.map { |v| xyz(v.position, tr) }
          bb = bbox_points(verts)
          n = e.normal.transform(tr)
          area_sf = e.area * FT * FT
          rec = {
            'type' => 'Face', 'path' => path, 'tag' => tag_name(e),
            'persistent_id' => (e.persistent_id rescue nil),
            'vertices_ft' => verts, 'bounds_ft' => bb,
            'area_sf' => area_sf,
            'normal_world' => [n.x, n.y, n.z],
            'horizontal' => n.z.abs > 0.999,
            'material_front' => material_name(e.material),
            'material_back' => material_name(e.back_material),
            'hidden' => (e.hidden? rescue false)
          }
          faces << rec
          if rec['horizontal'] && area_sf >= 100.0 && bb && (bb[2][1] - bb[2][0]) < 0.01
            level_candidates << {'z_ft' => bb[2][0], 'area_sf' => area_sf, 'bounds_ft' => bb, 'path' => path, 'tag' => tag_name(e)}
          end
        elsif e.is_a?(Sketchup::Edge)
          p1 = xyz(e.start.position, tr); p2 = xyz(e.end.position, tr)
          edges << {'type'=>'Edge','path'=>path,'tag'=>tag_name(e),'start_ft'=>p1,'end_ft'=>p2,'length_ft'=>e.length*FT,'soft'=>e.soft?,'smooth'=>e.smooth?,'hidden'=>e.hidden?}
        end
      end
    end

    walk.call(model.entities, Geom::Transformation.new, [], 0)
    levels = level_candidates.group_by { |r| (r['z_ft'] * 100.0).round / 100.0 }.map do |z, items|
      {'z_ft'=>z,'face_count'=>items.length,'total_area_sf'=>items.sum{|x|x['area_sf']},'faces'=>items.sort_by{|x|-x['area_sf']}.first(30)}
    end.sort_by{|x|x['z_ft']}

    # Group component instances by name/tag keywords for direct audit navigation.
    keyword_sets = {
      'walls' => /wall|partition|masonry|sheath|stud|core|shaft/i,
      'openings' => /opening|void|hole|cutout|rough.?opening/i,
      'windows' => /window|glaz|storefront|curtain/i,
      'doors' => /door|entry|slider|sliding|passage/i,
      'roof' => /roof|parapet|doghouse|deck|canopy|pergola|scupper/i,
      'stairs' => /stair|step|tread|riser|landing|helix|guard|handrail/i,
      'interiors' => /room|bath|kitchen|bedroom|closet|pantry|powder|laundry|sauna|shower|tub|vanity|millwork/i,
      'levels' => /level|floor|slab|foundation|basement|lower|first|second|roof/i
    }
    classified = {}
    keyword_sets.each do |key, rx|
      classified[key] = instances.select { |r| (r['name'].to_s + ' ' + r['tag'].to_s + ' ' + r['path'].join(' ')).match?(rx) }
    end

    {
      'project' => '2300 W Cullom',
      'job' => '26-030',
      'extractor' => 'SketchUp 2027 Ruby API',
      'sketchup_version' => Sketchup.version,
      'model_path' => model.path,
      'model_title' => model.title,
      'model_guid' => (model.guid rescue nil),
      'units' => model.options['UnitsOptions'].to_h rescue {},
      'axes_origin_ft' => xyz(ORIGIN, Geom::Transformation.new),
      'model_bounds_ft' => (bbox_points(model.bounds.corner(0..7).map{|p|xyz(p,Geom::Transformation.new)}) rescue nil),
      'counts' => counts,
      'tags' => tags.keys.sort,
      'materials' => materials.keys.sort,
      'level_candidates' => levels,
      'instances' => instances,
      'classified_instances' => classified,
      'faces' => faces,
      'edges' => edges
    }
  end

  def run
    model = Sketchup.active_model
    raise 'No active SketchUp model. Open the exact Nov 25 SKP first.' unless model && !model.path.to_s.empty?
    data = collect(model)
    base = File.basename(model.path, File.extname(model.path)).gsub(/[^A-Za-z0-9_-]+/, '_')
    json_path = File.join(OUT_DIR, base + '_SKETCHUP_NATIVE_GEOMETRY.json')
    summary_path = File.join(OUT_DIR, base + '_SKETCHUP_NATIVE_SUMMARY.txt')
    File.write(json_path, JSON.pretty_generate(data))
    summary = []
    summary << "Model: #{data['model_title']}"
    summary << "Path: #{data['model_path']}"
    summary << "SketchUp: #{data['sketchup_version']}"
    summary << "Counts: #{data['counts'].sort.map{|k,v|"#{k}=#{v}"}.join(', ')}"
    summary << "Tags: #{data['tags'].length}; Materials: #{data['materials'].length}; Instances: #{data['instances'].length}; Faces: #{data['faces'].length}; Edges: #{data['edges'].length}"
    summary << 'Level / horizontal large-face candidates (ft):'
    data['level_candidates'].each{|l|summary << "  z=#{l['z_ft']} | faces=#{l['face_count']} | aggregate area=#{l['total_area_sf'].round(1)} SF"}
    data['classified_instances'].each{|k,arr|summary << "#{k}: #{arr.length}"}
    summary << "JSON: #{json_path}"
    File.write(summary_path, summary.join("\n"))
    puts summary.join("\n")
    UI.messagebox("Cullom SketchUp extraction complete.\n#{json_path}\n#{summary_path}")
    [json_path, summary_path]
  end
end

CullomR35SketchUp2027Extractor.run

