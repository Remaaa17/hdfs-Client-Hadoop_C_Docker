# Runs inside the HBase container with: hbase org.jruby.Main hbase.rb ACTION args...
# Works with HBase 1.2 and its old Ruby 1.8, so no new Ruby features. Every value in and out is base64.
include Java
java_import 'org.apache.hadoop.hbase.HBaseConfiguration'
java_import 'org.apache.hadoop.hbase.TableName'
java_import 'org.apache.hadoop.hbase.HTableDescriptor'
java_import 'org.apache.hadoop.hbase.HColumnDescriptor'
java_import 'org.apache.hadoop.hbase.CellUtil'
java_import 'org.apache.hadoop.hbase.client.ConnectionFactory'
java_import 'org.apache.hadoop.hbase.client.Scan'
java_import 'org.apache.hadoop.hbase.client.Put'
java_import 'org.apache.hadoop.hbase.client.Delete'

def out(*f)
  puts "@@BDC\t" + f.map { |x| [x.to_s].pack('m').delete("\n") }.join("\t")
end
def str(bytes)
  String.from_java_bytes(bytes)
end

action = ARGV[0]
args = ARGV[1..-1].map { |a| a[1..-1].unpack('m')[0] }   # a leading = keeps empty values
conf = HBaseConfiguration.create
conf.set('hbase.client.retries.number', '3')
conf.set('hbase.rpc.timeout', '15000')
conf.set('hbase.client.operation.timeout', '20000')
conn = ConnectionFactory.createConnection(conf)
begin
  admin = conn.getAdmin
  case action
  when 'tables'
    admin.listTables.each do |t|
      n = t.getTableName
      out n.getNameAsString, admin.isTableEnabled(n), *t.getFamiliesKeys.map { |f| str(f) }
    end
  when 'namespaces'
    admin.listNamespaceDescriptors.each { |n| out n.getName }
  when 'scan'
    scan = Scan.new
    scan.setCaching(100)
    scan.setStartRow(args[1].to_java_bytes) if args[1] != ''
    left = args[2].to_i
    table = conn.getTable(TableName.valueOf(args[0]))
    rows = table.getScanner(scan)
    while left > 0 && (r = rows.next)
      left -= 1
      r.rawCells.each do |c|
        out str(CellUtil.cloneRow(c)), str(CellUtil.cloneFamily(c)), str(CellUtil.cloneQualifier(c)), str(CellUtil.cloneValue(c)), c.getTimestamp
      end
    end
    rows.close
  when 'put'
    put = Put.new(args[1].to_java_bytes)
    put.addColumn(args[2].to_java_bytes, args[3].to_java_bytes, args[4].to_java_bytes)
    conn.getTable(TableName.valueOf(args[0])).put(put)
    out 'ok'
  when 'deleterow'
    conn.getTable(TableName.valueOf(args[0])).delete(Delete.new(args[1].to_java_bytes))
    out 'ok'
  when 'create'
    t = HTableDescriptor.new(TableName.valueOf(args[0]))
    args[1..-1].each { |f| t.addFamily(HColumnDescriptor.new(f)) }
    admin.createTable(t)
    out 'ok'
  when 'drop'
    n = TableName.valueOf(args[0])
    admin.disableTable(n) if admin.isTableEnabled(n)
    admin.deleteTable(n)
    out 'ok'
  end
ensure
  conn.close
end
