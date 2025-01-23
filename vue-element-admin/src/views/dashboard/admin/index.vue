<template>
  <div class="dashboard-editor-container">
    <!-- <github-corner class="github-corner" /> -->

    <panel-group :total="total" :right="right" :wrong="wrong" :accuracy="accuracy" @handleSetLineChartData="handleSetLineChartData" />

    <el-row style="background:#fff;padding:16px 16px 0;margin-bottom:32px;">
      <line-chart :chart-data="lineChartData" :data="data" />
    </el-row>

    <el-row :gutter="32">
      <el-col :xs="24" :sm="24" :lg="8">
        <div class="chart-wrapper">
          <raddar-chart ref="myraddarchart" />
        </div>
      </el-col>
      <el-col :xs="24" :sm="24" :lg="8">
        <div class="chart-wrapper">
          <pie-chart ref="mypiechart" />
        </div>
      </el-col>
      <el-col :xs="24" :sm="24" :lg="8">
        <div class="chart-wrapper">
          <bar-chart ref="mybarchart" />
        </div>
      </el-col>
    </el-row>

    <!--    <el-row :gutter="8">
      <el-col :xs="{span: 24}" :sm="{span: 24}" :md="{span: 24}" :lg="{span: 12}" :xl="{span: 12}" style="padding-right:8px;margin-bottom:30px;">
        <transaction-table />
      </el-col>
      <el-col :xs="{span: 24}" :sm="{span: 12}" :md="{span: 12}" :lg="{span: 6}" :xl="{span: 6}" style="margin-bottom:30px;">
        <todo-list />
      </el-col>
      <el-col :xs="{span: 24}" :sm="{span: 12}" :md="{span: 12}" :lg="{span: 6}" :xl="{span: 6}" style="margin-bottom:30px;">
        <box-card />
      </el-col>
    </el-row> -->
  </div>
</template>

<script>
import GithubCorner from '@/components/GithubCorner'
import PanelGroup from './components/PanelGroup'
import LineChart from './components/LineChart'
import RaddarChart from './components/RaddarChart'
import PieChart from './components/PieChart'
import BarChart from './components/BarChart'
import TransactionTable from './components/TransactionTable'
import TodoList from './components/TodoList'
import BoxCard from './components/BoxCard'
import axios from 'axios'
const lineChartData = {
  newVisitis: {
    expectedData: [100, 120, 161, 134, 105, 160, 165],
    actualData: [120, 82, 91, 154, 162, 140, 145]
  },
  messages: {
    expectedData: [200, 192, 120, 144, 160, 130, 140],
    actualData: [180, 160, 151, 106, 145, 150, 130]
  },
  purchases: {
    expectedData: [80, 100, 121, 104, 105, 90, 100],
    actualData: [120, 90, 100, 138, 142, 130, 130]
  },
  shoppings: {
    expectedData: [130, 140, 141, 142, 145, 150, 160],
    actualData: [120, 82, 91, 154, 162, 140, 130]
  }
}

export default {
  name: 'DashboardAdmin',
  components: {
    GithubCorner,
    PanelGroup,
    LineChart,
    RaddarChart,
    PieChart,
    BarChart,
    TransactionTable,
    TodoList,
    BoxCard
  },
  data() {
    return {
      lineChartData: lineChartData.newVisitis,
      data: {},
      raddaChartData: {},
      total: 200,
      right: 198,
      wrong: 2,
      accuracy: 99
    }
  },
  // methods: {
  //   handleSetLineChartData(type) {
  //     this.lineChartData = lineChartData[type]
  //   }
  // },
  mounted() {
    this.getList()
  },
  methods: {
    handleSetLineChartData(type) {
      this.lineChartData = lineChartData[type]
    },
    getList() {
      this.listLoading = true
      var that = this
      axios.post('/api/get_data', {
        username: 'admin'
      })
        .then(function(response) {
          console.log(response)
          console.log(response.status)
          console.log(response.data.data.data_list)
          that.data = response.data
          console.log(that.data)
          console.log('==========')
          console.log(response.data.data.statistics)

          var statistics = response.data.data.statistics
          let right, wrong, total, acc

          right = statistics.map(i => i.right_counts)
          wrong = statistics.map(i => i.wrong_counts)
          total = statistics.map(i => i.prediction_counts)
          acc = statistics.map(i => i.accuracy_rate)
          console.log('==========')
          console.log(total)
          console.log(lineChartData)
          lineChartData.newVisitis.expectedData = total
          lineChartData.newVisitis.actualData = right
          lineChartData.messages.expectedData = total
          lineChartData.messages.actualData = right
          lineChartData.purchases.expectedData = total
          lineChartData.purchases.actualData = wrong
          lineChartData.shoppings.expectedData = acc
          lineChartData.shoppings.actualData = acc
          that.total = total.reduce((accumulator, currentValue) => accumulator + currentValue, 0)
          that.right = right.reduce((accumulator, currentValue) => accumulator + currentValue, 0)
          that.wrong = wrong.reduce((accumulator, currentValue) => accumulator + currentValue, 0)
          that.accuracy = that.right / that.total * 100

          console.log(lineChartData)

          // data: [
          //   {
          //     value: [5000, 7000, 12000, 11000, 15000, 14000],
          //     name: 'Allocated Budget'
          //   },
          //   {
          //     value: [4000, 9000, 15000, 15000, 13000, 11000],
          //     name: 'Expected Spending'
          //   },
          //   {
          //     value: [5500, 11000, 12000, 15000, 12000, 12000],
          //     name: 'Actual Spending'
          //   }
          // ],

          // that.raddaChartData ={data:[{value:total,name:"total"},{value:right,name:"right"},{value:wrong,name:"wrong"}]}
          that.raddaChartData = [{ value: total, name: 'total' }, { value: right, name: 'right' }, { value: wrong, name: 'wrong' }]

          console.log(that.raddaChartData)
          that.$refs.myraddarchart.initChart(that.raddaChartData, Math.max(total) + 2)

          // data: [
          //   { value: 320, name: 'Industries' },
          //   { value: 240, name: 'Technology' },
          //   { value: 149, name: 'Forex' },
          //   { value: 100, name: 'Gold' },
          //   { value: 59, name: 'Forecasts' }
          // ],
          // d = [];
          // d=statistics.map(i=>{"value":i.accuracy_rate*100,"name": i.disease_name})
          // d=statistics.map(function(i){return i.accuracy_rate*100})
          const d = statistics.map(i => {
            return {
              'value': i.accuracy_rate * 100,
              'name': i.disease_name
            }
          })
          // d=statistics.map(function(i){
          //   t={}
          //   t["value"]=i.accuracy_rate*100
          //   t['name']= i.disease_name
          //   return t
          // )
          console.log('9999999')
          console.log(d)
          that.$refs.mypiechart.initChart(d)
          that.$refs.mybarchart.initChart(right, wrong)
          // that.total = response.data.data.total
          // that.list = response.data.data.data_list
          // that.listLoading = false
        })
        .catch(function(error) {
          console.log(error)
        })
      // fetchList(this.listQuery).then(response => {
      //   this.list = response.data.items
      //   this.total = response.data.total
      //   this.listLoading = false
      // })
    }
  }
}
</script>

<style lang="scss" scoped>
.dashboard-editor-container {
  padding: 32px;
  background-color: rgb(240, 242, 245);
  position: relative;

  .github-corner {
    position: absolute;
    top: 0px;
    border: 0;
    right: 0;
  }

  .chart-wrapper {
    background: #fff;
    padding: 16px 16px 0;
    margin-bottom: 32px;
  }
}

@media (max-width:1024px) {
  .chart-wrapper {
    padding: 8px;
  }
}
</style>
