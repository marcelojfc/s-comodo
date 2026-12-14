#!/usr/bin/env ruby
require 'minitest/autorun'
require_relative 'trilingual-contract'
class ContractTest < Minitest::Test
  def setup
    @base = {'articles'=>{'OLD'=>{'it'=>'old.md'},'FULL'=>{'it'=>'a','es'=>'b','en'=>'c'}}}
    @groups = {'OLD'=>{'it'=>{}},'FULL'=>{'it'=>{},'es'=>{},'en'=>{}}}
    @debt = %w[OLD:en OLD:es]
  end
  def test_legacy_debt_allowed
    assert_empty evaluate(@groups,@base,@debt)[1]
  end
  def test_new_single_language_blocked
    @groups['NEW']={'it'=>{}}
    assert_includes evaluate(@groups,@base,@debt)[1], 'unapproved missing language: NEW:en'
  end
  def test_new_trilingual_passes
    @groups['NEW']={'it'=>{},'es'=>{},'en'=>{}}
    assert_empty evaluate(@groups,@base,@debt)[1]
  end
  def test_translation_reduces_debt
    @groups['OLD']['en']={}
    assert_includes evaluate(@groups,@base,@debt)[1], 'stale exception (remove after approved translation): OLD:en'
    assert_empty evaluate(@groups,@base,['OLD:es'])[1]
  end
  def test_no_removal_of_complete_edition
    @groups['FULL'].delete('en')
    assert_includes evaluate(@groups,@base,@debt)[1], 'historical edition removed: FULL:en'
  end
  def test_no_new_exception
    @groups['NEW']={'it'=>{}}
    assert_includes evaluate(@groups,@base,@debt+['NEW:en'])[1], 'non-historical exception: NEW:en'
  end
  def test_duplicate_exception
    assert_includes evaluate(@groups,@base,@debt+['OLD:en'])[1], 'duplicate exception'
  end
  def test_history_cannot_be_rewritten
    assert_includes history_errors({'articles'=>{}}, @debt, @base, @debt), 'historical baseline modified'
  end
  def test_paid_down_debt_cannot_return
    assert_includes history_errors(@base, @debt, @base, ['OLD:es']), 'translation debt reintroduced: OLD:en'
  end
  def test_initial_migration_and_reduction_allowed
    assert_empty history_errors(@base, @debt, nil, nil)
    assert_empty history_errors(@base, ['OLD:es'], @base, @debt)
  end
end
