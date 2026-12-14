# Godot iOS Xcode projesinde imzayı elle (Manual) dağıtım imzasına çevirir.
# Profil yalnız uygulama hedefine atanır.
# Kullanım: ruby set_signing_godot.rb <proje.xcodeproj> <team_id> <profile_name>
require 'xcodeproj'

proj_path, team, profile = ARGV
project = Xcodeproj::Project.open(proj_path)
project.native_targets.each do |t|
  is_app = t.product_type == 'com.apple.product-type.application'
  t.build_configurations.each do |c|
    s = c.build_settings
    s['CODE_SIGN_STYLE'] = 'Manual'
    s['DEVELOPMENT_TEAM'] = team
    s['CODE_SIGN_IDENTITY'] = 'Apple Distribution'
    s['CODE_SIGN_IDENTITY[sdk=iphoneos*]'] = 'Apple Distribution'
    s['PROVISIONING_PROFILE'] = ''
    s['PROVISIONING_PROFILE_SPECIFIER'] = is_app ? profile : ''
  end
  attrs = (project.root_object.attributes['TargetAttributes'] ||= {})
  (attrs[t.uuid] ||= {})['ProvisioningStyle'] = 'Manual'
  attrs[t.uuid]['DevelopmentTeam'] = team
  puts "#{t.name}: manuel dağıtım imzası ayarlandı#{is_app ? ' (uygulama)' : ''}"
end
project.save
