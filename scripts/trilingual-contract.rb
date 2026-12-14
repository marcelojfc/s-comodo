#!/usr/bin/env ruby
# Editorial inventory and progressive three-language publication contract.
require 'json'
require 'yaml'
require 'date'
require 'fileutils'
LANGS = %w[it es en].freeze
ROOT = File.expand_path('..', __dir__)
BASE = File.join(ROOT, 'editorial', 'international-2')
def read_json(path)
  JSON.parse(File.read(path, encoding: 'UTF-8'))
end
def frontmatter(path)
  raw = File.read(path, encoding: 'UTF-8').sub(/\A\uFEFF/, '')
  match = raw.match(/\A---\s*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\z)/m)
  raise 'missing YAML front matter' unless match
  data = YAML.safe_load(match[1], permitted_classes: [Date, Time], aliases: true)
  raise 'front matter must be a mapping' unless data.is_a?(Hash)
  data
end
def evaluate(groups, baseline, exceptions)
  errors = []
  original = baseline.fetch('articles')
  original.each do |id, editions|
    editions.each_key do |lang|
      errors << "historical edition removed: #{id}:#{lang}" unless groups.dig(id, lang)
    end
  end
  historical_missing = original.flat_map { |id, editions| (LANGS - editions.keys).map { |l| "#{id}:#{l}" } }.sort
  missing = groups.flat_map { |id, editions| (LANGS - editions.keys).map { |l| "#{id}:#{l}" } }.sort
  errors << 'duplicate exception' unless exceptions.uniq == exceptions
  (exceptions - historical_missing).each { |x| errors << "non-historical exception: #{x}" }
  (missing - exceptions).each { |x| errors << "unapproved missing language: #{x}" }
  (exceptions - missing).each { |x| errors << "stale exception (remove after approved translation): #{x}" }
  [missing, errors]
end
def main
  baseline = read_json(File.join(BASE, 'baseline.json'))
  exceptions = read_json(File.join(BASE, 'translation-debt.json')).fetch('missing')
  groups = {}
  errors = []
  urls = {}
  Dir.glob(File.join(ROOT, '_posts', '**', '*')).sort.each do |path|
    next unless File.file?(path) && %w[.md .markdown .html].include?(File.extname(path).downcase)
    rel = path.delete_prefix(ROOT + '/')
    begin
      f = frontmatter(path)
      id, lang = f.values_at('article_id', 'lang')
      raise 'missing/invalid article_id' unless id.is_a?(String) && id.match?(/\A[A-Z0-9][A-Z0-9-]*\z/)
      raise 'missing/invalid lang' unless LANGS.include?(lang)
      raise 'missing title' unless f['title'].is_a?(String) && !f['title'].strip.empty?
      raise 'unapproved edition' unless f['reviewed'] == true && f['editorial_status'] == 'pubblicato' && f['published'] != false
      editions = (groups[id] ||= {})
      raise "duplicate edition #{id}:#{lang}" if editions.key?(lang)
      permalink = f['permalink']
      if permalink
        raise 'invalid permalink' unless permalink.is_a?(String) && permalink.start_with?('/') && permalink.end_with?('/')
        raise "duplicate permalink #{permalink}" if urls.key?(permalink)
        raise 'language/permalink mismatch' if (lang == 'it' && permalink.match?(%r{\A/(es|en)/})) || (lang != 'it' && !permalink.start_with?("/#{lang}/"))
        urls[permalink] = rel
      elsif !baseline.dig('articles', id, lang)
        raise 'new edition must have explicit permalink'
      end
      editions[lang] = {'path'=>rel, 'title'=>f['title'], 'permalink'=>permalink, 'reviewed'=>true, 'editorial_status'=>f['editorial_status']}
    rescue StandardError => e
      errors << "#{rel}: #{e.message}"
    end
  end
  missing, gate_errors = evaluate(groups, baseline, exceptions)
  errors.concat(gate_errors)
  total = groups.values.sum(&:length)
  report = {'baseline_commit'=>baseline['baseline_commit'], 'articles'=>groups.size, 'editions'=>total,
            'target_editions'=>groups.size*3, 'missing_count'=>missing.size,
            'per_language'=>LANGS.to_h { |l| [l, groups.values.count { |g| g.key?(l) }] },
            'complete_articles'=>groups.values.count { |g| g.size == 3 },
            'missing'=>missing, 'errors'=>errors, 'inventory'=>groups.sort.to_h}
  if ENV['SCOMODO_INVENTORY_REPORT']
    dest = ENV.fetch('SCOMODO_INVENTORY_REPORT')
    FileUtils.mkdir_p(File.dirname(dest))
    File.write(dest, JSON.pretty_generate(report) + "\n")
  end
  puts JSON.pretty_generate(report.reject { |k,_| k == 'inventory' })
  exit(errors.empty? ? 0 : 1)
end
main if $PROGRAM_NAME == __FILE__
